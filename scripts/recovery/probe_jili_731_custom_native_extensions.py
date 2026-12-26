#!/usr/bin/env python3
"""Probe JILI 731 exact Cocos native URLs using custom extensions from the import pack."""
# Trigger workflow after its workflow definition is committed.
import concurrent.futures
import hashlib
import json
import time
from pathlib import Path
from urllib.request import Request, urlopen
from urllib.parse import quote
from urllib.error import HTTPError, URLError

ROOT = Path(".")
BASE = "https://casino-wbgame.jiligames.com/plinkofootball/assets/game/"
MAPPING = ROOT / "recovery/731/firecrawl-network/NATIVE-274-REFERENCE-MAPPING-2026-12-26.json"
CONFIG = ROOT / "recovery/731/assets/game/config.a8fda.json"
IMPORT = ROOT / "recovery/731/assets/game/import/09/09642f7c3.7ae65.json"
OUT = ROOT / "recovery/731/recovered-native/custom-extension-probe"
UA = "Mozilla/5.0 (compatible; JILI-public-asset-audit/1.4)"

def collect_extension_tuples(value, token, path="$", found=None):
    if found is None:
        found = []
    if isinstance(value, list):
        if len(value) >= 3 and value[1] == token and isinstance(value[2], str) and value[2].startswith("."):
            found.append({"tuple": value[:3], "importPath": path})
        for i, child in enumerate(value):
            collect_extension_tuples(child, token, f"{path}[{i}]", found)
    elif isinstance(value, dict):
        for key, child in value.items():
            collect_extension_tuples(child, token, f"{path}.{key}", found)
    return found

def signature(body):
    return body[:24].hex()

def fetch_one(item):
    url = item["url"]
    req = Request(url, headers={"User-Agent": UA, "Accept": "*/*"})
    try:
        with urlopen(req, timeout=12) as response:
            body = response.read()
            status = response.status
            content_type = response.headers.get("Content-Type", "")
        if status != 200 or len(body) < 16:
            return {"index": item["index"], "url": url, "httpStatus": status,
                    "bytes": len(body), "status": "not_saved"}
        head = body[:1024].lstrip().lower()
        if head.startswith((b"<!doctype html", b"<html", b"<?xml")) or b"404 not found" in head:
            return {"index": item["index"], "url": url, "httpStatus": status,
                    "bytes": len(body), "status": "html_or_error_body"}
        filename = f"{item['index']:03d}-{item['variant']}-{item['uuid']}.{item['version']}{item['extension']}"
        destination = OUT / filename
        destination.parent.mkdir(parents=True, exist_ok=True)
        destination.write_bytes(body)
        return {
            **item, "url": url, "httpStatus": status, "contentType": content_type,
            "bytes": len(body), "sha256": hashlib.sha256(body).hexdigest(),
            "first24Hex": signature(body), "path": str(destination),
            "status": "unclassified_public_candidate"
        }
    except HTTPError as exc:
        return {"index": item["index"], "url": url, "httpStatus": exc.code, "status": "http_error"}
    except (URLError, TimeoutError, OSError) as exc:
        return {"index": item["index"], "url": url, "status": "request_error", "error": str(exc)}

def main():
    mapping = json.loads(MAPPING.read_text())
    config = json.loads(CONFIG.read_text())
    imported = json.loads(IMPORT.read_text())
    tasks = []
    for entry in mapping.get("unresolvedEntries", []):
        index = int(entry["index"])
        uuid = entry["uuid"]
        version = str(entry["version"])
        token = entry["assetPath"][0]
        config_path = config.get("paths", {}).get(str(index))
        if not config_path or config_path[0] != token or config["uuids"][index] != uuid:
            raise RuntimeError(f"Config/mapping mismatch at index {index}")
        native_version_map = config.get("versions", {}).get("native", [])
        version_by_index = {str(native_version_map[i]): str(native_version_map[i+1])
                            for i in range(0, len(native_version_map), 2)}
        if version_by_index.get(str(index)) != version:
            raise RuntimeError(f"Native version mismatch at index {index}")
        matches = collect_extension_tuples(imported, token)
        extensions = sorted({m["tuple"][2] for m in matches})
        if len(extensions) != 1:
            raise RuntimeError(f"Expected one import extension for {token}; found {extensions}")
        extension = extensions[0]
        # Cocos 3.8.8 loader: native/{uuid[:2]}/{uuid}.{nativeVersion}{nativeExt}
        engine_path = f'native/{uuid[:2]}/{uuid}.{version}{extension}'
        variants = [
            ("compressed_uuid_engine", engine_path),
            ("decoded_uuid", f'native/{entry["decodedUuid"][:2]}/{entry["decodedUuid"]}.{version}{extension}'),
            ("compressed_uuid_percent_encoded", f'native/{uuid[:2]}/{quote(uuid, safe="")}.{version}{extension}'),
            ("asset_path_hash_prefixed", f'native/{token[:2]}/{token}.{version}{extension}'),
            ("asset_path_hash_unprefixed", f'native/{token}.{version}{extension}')
        ]
        for variant, path in variants:
            tasks.append({
                "index": index, "uuid": uuid, "decodedUuid": entry["decodedUuid"],
                "version": version, "assetPathToken": token, "extension": extension,
                "importMetadataMatches": matches, "variant": variant,
                "url": BASE + path, "loaderPath": path, "engineExpectedPath": engine_path,
                "configType": config.get("types", [])[config_path[1]]
            })

    OUT.mkdir(parents=True, exist_ok=True)
    results = []
    with concurrent.futures.ThreadPoolExecutor(max_workers=12) as pool:
        futures = [pool.submit(fetch_one, task) for task in tasks]
        for future in concurrent.futures.as_completed(futures):
            result = future.result()
            results.append(result)
            print(json.dumps({"index": result.get("index"), "status": result.get("status"),
                              "httpStatus": result.get("httpStatus"), "bytes": result.get("bytes")}), flush=True)
    results.sort(key=lambda x: x["index"])
    saved = [x for x in results if x.get("path")]
    report = {
        "catalogueId": 731,
        "title": "Plinko Football",
        "capturedAtUtc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "method": "anonymous_public_custom_native_extension_probe_with_path_variants",
        "unresolvedInputCount": len(tasks),
        "candidateRequests": len(tasks),
        "pathVariants": ["compressed_uuid_engine", "decoded_uuid", "compressed_uuid_percent_encoded", "asset_path_hash_prefixed", "asset_path_hash_unprefixed"],
        "extensionSource": str(IMPORT),
        "loaderSource": "recovery/731/cocos-js/cc.25ce2.js",
        "loaderRule": "native/{uuid[:2]}/{uuid}.{nativeVersion}{nativeExt}",
        "savedCandidates": len(saved),
        "assets": results,
        "limitations": [
            "HTTP 200 and a non-HTML body do not by themselves prove the payload is a valid game asset.",
            "Every candidate must be checked for file format and exact UUID/version/extension correspondence before updating recovery counts.",
            "Only anonymous public GET requests were made; no access controls were bypassed.",
            "Gameplay remains unverified."
        ]
    }
    (OUT / "CUSTOM-EXTENSION-PROBE-REPORT-2026-12-26.json").write_text(json.dumps(report, indent=2) + "\n")
    print(json.dumps({"candidateRequests": len(tasks), "savedCandidates": len(saved)}), flush=True)

if __name__ == "__main__":
    main()
