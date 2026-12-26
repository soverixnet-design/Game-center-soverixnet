#!/usr/bin/env python3
"""Validate the 50 JILI 731 custom-extension candidates as real MP3 payloads."""
import hashlib
import json
import subprocess
import time
from pathlib import Path

REPORT = Path("recovery/731/recovered-native/custom-extension-probe/CUSTOM-EXTENSION-PROBE-REPORT-2026-12-26.json")
OUT = REPORT.parent / "CUSTOM-EXTENSION-VALIDATION-REPORT-2026-12-26.json"

def probe(path):
    command = [
        "ffprobe", "-v", "error", "-f", "mp3",
        "-show_entries", "format=format_name,duration,size:stream=codec_name,codec_type,sample_rate,channels,bit_rate",
        "-of", "json", str(path)
    ]
    result = subprocess.run(command, capture_output=True, text=True)
    parsed = {}
    if result.stdout.strip():
        try:
            parsed = json.loads(result.stdout)
        except json.JSONDecodeError:
            pass
    streams = parsed.get("streams", [])
    fmt = parsed.get("format", {})
    mp3_stream = any(s.get("codec_name") == "mp3" and s.get("codec_type") == "audio" for s in streams)
    try:
        duration = float(fmt.get("duration", 0))
    except (TypeError, ValueError):
        duration = 0.0
    return {
        "exitCode": result.returncode,
        "formatName": fmt.get("format_name"),
        "durationSeconds": duration,
        "size": int(fmt.get("size", 0) or 0),
        "streams": streams,
        "stderr": result.stderr[-1000:],
        "validMp3": result.returncode == 0 and mp3_stream and duration > 0
    }

def main():
    source = json.loads(REPORT.read_text())
    assets = [x for x in source.get("assets", []) if x.get("path")]
    results = []
    for item in assets:
        path = Path(item["path"])
        if not path.is_file():
            results.append({"index": item["index"], "path": str(path), "valid": False, "error": "file_missing"})
            continue
        data = path.read_bytes()
        digest = hashlib.sha256(data).hexdigest()
        id3 = data[:3] == b"ID3"
        audio = probe(path)
        exact_map = (
            item.get("variant") == "decoded_uuid"
            and item.get("url", "").endswith(f'{item["decodedUuid"]}.{item["version"]}{item["extension"]}')
            and item.get("importMetadataMatches")
        )
        results.append({
            "index": item["index"], "uuid": item["uuid"], "decodedUuid": item["decodedUuid"],
            "version": item["version"], "extension": item["extension"], "url": item["url"],
            "path": str(path), "bytes": len(data), "expectedBytes": item["bytes"],
            "sha256": digest, "expectedSha256": item["sha256"],
            "id3Header": id3, "exactImportAndConfigMapping": bool(exact_map),
            "ffprobe": audio,
            "valid": len(data) == item["bytes"] and digest == item["sha256"] and id3 and bool(exact_map) and audio["validMp3"]
        })
    valid = [x for x in results if x.get("valid")]
    report = {
        "catalogueId": 731,
        "title": "Plinko Football",
        "validatedAtUtc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "method": "local_sha256_id3_ffprobe_validation_no_network",
        "inputCandidates": len(assets),
        "validMp3Assets": len(valid),
        "invalidAssets": len(results) - len(valid),
        "uniqueSha256": len({x.get("sha256") for x in results if x.get("sha256")}),
        "assets": results,
        "limitations": [
            "MP3 stream validity and exact public URL/config/import mapping are checked; game-level audio playback is not tested.",
            "No new network requests are made by this validation workflow.",
            "Gameplay remains unverified."
        ]
    }
    OUT.write_text(json.dumps(report, indent=2) + "\n")
    print(json.dumps({"inputCandidates": len(assets), "validMp3Assets": len(valid), "invalidAssets": len(results)-len(valid)}))

if __name__ == "__main__":
    main()
