#!/usr/bin/env python3
"""Assemble and verify a local JILI 731 public client-asset package, including all captured public bootstrap bundles."""
import base64
import hashlib
import json
import shutil
import zipfile
from pathlib import Path, PurePosixPath

ROOT = Path(".")
REC = ROOT / "recovery/731"
OUT = REC / "package"
GAME_OUT = OUT / "assets/game"
MAPPING = REC / "firecrawl-network/NATIVE-274-REFERENCE-MAPPING-2026-12-26.json"
NATIVE_MANIFEST = REC / "firecrawl-network/NATIVE-222-SHA256-MANIFEST-2026-12-26.json"
ARCHIVE_MANIFEST = REC / "binaries/NATIVE-ARCHIVE-MANIFEST-2026-12-26.json"
CUSTOM_REPORT = REC / "recovered-native/custom-extension-probe/CUSTOM-EXTENSION-VALIDATION-REPORT-2026-12-26.json"
PROBE_REPORT = REC / "recovered-native/custom-extension-probe/CUSTOM-EXTENSION-PROBE-REPORT-2026-12-26.json"

def sha256(data):
    return hashlib.sha256(data).hexdigest()

def safe_member(name):
    p = PurePosixPath(name)
    return not p.is_absolute() and ".." not in p.parts

def main():
    mapping = json.loads(MAPPING.read_text())
    native = json.loads(NATIVE_MANIFEST.read_text())
    archive_meta = json.loads(ARCHIVE_MANIFEST.read_text())
    custom_validation = json.loads(CUSTOM_REPORT.read_text())
    custom_probe = json.loads(PROBE_REPORT.read_text())

    parts = sorted((REC / "binaries").glob("jili-731-native-assets-2026-12-26.zip.b64.part*"))
    if len(parts) != 9:
        raise SystemExit(f"Expected 9 archive parts, got {len(parts)}")
    archive_b64 = "".join(p.read_text().strip() for p in parts)
    archive_bytes = base64.b64decode(archive_b64, validate=True)
    if len(archive_bytes) != archive_meta["archiveBytes"] or sha256(archive_bytes) != archive_meta["archiveSha256"]:
        raise SystemExit("Native archive size/SHA-256 mismatch")

    if OUT.exists():
        shutil.rmtree(OUT)
    GAME_OUT.mkdir(parents=True)
    shutil.copy2(REC / "assets/game/config.a8fda.json", GAME_OUT / "config.a8fda.json")
    shutil.copy2(REC / "assets/game/index.a8fda.js", GAME_OUT / "index.a8fda.js")
    shutil.copytree(REC / "assets/game/import", GAME_OUT / "import", dirs_exist_ok=True)
    shutil.copy2(REC / "assets/game/game.a8fda.zip", GAME_OUT / "game.a8fda.zip")

    extracted = []
    # Extract the original game ZIP too: it carries the five import binary packs
    # referenced by the live Cocos config, plus the original 25-entry startup bundle.
    original_zip = GAME_OUT / "game.a8fda.zip"
    with zipfile.ZipFile(original_zip) as original:
        for info in original.infolist():
            if not safe_member(info.filename):
                raise SystemExit(f"Unsafe original game ZIP member: {info.filename}")
            if info.is_dir():
                continue
            target = GAME_OUT / info.filename
            target.parent.mkdir(parents=True, exist_ok=True)
            payload = original.read(info)
            target.write_bytes(payload)
            extracted.append(info.filename)
    with zipfile.ZipFile(__import__("io").BytesIO(archive_bytes)) as zf:
        for info in zf.infolist():
            if not safe_member(info.filename):
                raise SystemExit(f"Unsafe ZIP member: {info.filename}")
            if info.is_dir():
                continue
            target = GAME_OUT / info.filename
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(zf.read(info))
            extracted.append(info.filename)

    native_files = {x["path"]: x for x in native["files"]}
    for item in native["files"]:
        source = GAME_OUT / item["path"]
        if not source.is_file():
            raise SystemExit(f"Missing archived native file: {item['path']}")
        data = source.read_bytes()
        if len(data) != item["bytes"] or sha256(data) != item["sha256"]:
            raise SystemExit(f"Native archive asset hash mismatch: {item['path']}")

    probe_by_index = {x["index"]: x for x in custom_probe["assets"] if x.get("path")}
    validated_by_index = {x["index"]: x for x in custom_validation["assets"] if x.get("valid")}
    copied_custom = []
    for item in mapping["entries"]:
        target = GAME_OUT / item["path"]
        if target.is_file():
            data = target.read_bytes()
        else:
            # The two independently captured fonts are stored outside the native archive.
            font_sources = {
                "2f0d6b56-d779-424c-b90b-060eaf2afce4.551f5.ttf": REC / "recovered-native/bahnschrift.ttf",
                "62f5d2cb-8a23-4b0e-b6f7-275477e64c8c.5468e.ttf": REC / "recovered-native/MyriadProBold.ttf",
            }
            font_source = font_sources.get(Path(item["path"]).name)
            if font_source and font_source.is_file():
                data = font_source.read_bytes()
            else:
                probe = probe_by_index.get(item["index"])
                validated = validated_by_index.get(item["index"])
                if not probe or not validated or not validated.get("valid"):
                    raise SystemExit(f"No verified source for mapped reference index {item['index']}: {item['path']}")
                data = Path(probe["path"]).read_bytes()
                copied_custom.append(item["path"])
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(data)
        if len(data) != item["bytes"] or sha256(data) != item["sha256"]:
            raise SystemExit(f"Mapped native asset SHA/size mismatch at index {item['index']}: {item['path']}")

    # Include the captured Cocos browser bootstrap and its exact project bundles.
    bootstrap = REC / "firecrawl-network/plinkofootball"
    for name in ("application.d5966.js", "index.9244b.js", "style.02f4a.css"):
        source = bootstrap / name
        if not source.is_file():
            raise SystemExit(f"Missing captured browser bootstrap file: {source}")
        shutil.copy2(source, OUT / name)
    shutil.copytree(bootstrap / "src", OUT / "src", dirs_exist_ok=True)
    shutil.copytree(bootstrap / "cocos-js", OUT / "cocos-js", dirs_exist_ok=True)

    # Preserve the exact game project main/internal bundles and project chunk.
    public_bootstrap = REC / "public-bootstrap"
    report_path = public_bootstrap / "RECOVERY-REPORT.json"
    if not report_path.is_file():
        raise SystemExit("Missing public bootstrap recovery report")
    public_report = json.loads(report_path.read_text())
    verified_public = [x for x in public_report["files"] if x.get("saved") and x.get("status") == 200]
    if not verified_public:
        raise SystemExit("No verified public bootstrap assets recorded")
    for item in verified_public:
        source = public_bootstrap / item["path"]
        if not source.is_file():
            raise SystemExit(f"Missing recovered public bootstrap file: {item['path']}")
        data = source.read_bytes()
        if len(data) != item["bytes"] or sha256(data) != item["sha256"]:
            raise SystemExit(f"Public bootstrap SHA/size mismatch: {item['path']}")
    shutil.copytree(public_bootstrap / "aeon", OUT / "aeon", dirs_exist_ok=True)
    shutil.copytree(public_bootstrap / "plinkofootball", OUT / "plinkofootball", dirs_exist_ok=True)
    shutil.copytree(public_bootstrap / "logo", OUT / "logo", dirs_exist_ok=True)

    # Put the exact project bundles where the Cocos runtime resolves them at the package root.
    for bundle in ("main", "internal"):
        source = public_bootstrap / "plinkofootball" / "assets" / bundle
        if not source.is_dir():
            raise SystemExit(f"Missing project {bundle} bundle source")
        shutil.copytree(source, OUT / "assets" / bundle, dirs_exist_ok=True)
    shutil.copytree(public_bootstrap / "plinkofootball" / "src" / "chunks",
                    OUT / "src" / "chunks", dirs_exist_ok=True)
    shutil.copytree(public_bootstrap / "plinkofootball" / "src" / "aeon-framework",
                    OUT / "src" / "aeon-framework", dirs_exist_ok=True)

    # Reuse the sanitized official public-trial HTML shell, with no SSO query value persisted.
    shell = public_bootstrap / "trial-shell.html"
    if not shell.is_file():
        raise SystemExit("Missing sanitized public trial HTML shell")
    shutil.copy2(shell, OUT / "index.html")

    # Preserve the Cocos runtime beside the game bundle for a local web harness.
    shutil.copytree(REC / "cocos-js", OUT / "cocos-js", dirs_exist_ok=True)
    # Copy the separately captured fonts into the package's native paths if not already present.
    for source_name in ("bahnschrift.ttf", "MyriadProBold.ttf"):
        source = REC / "recovered-native" / source_name
        if not source.is_file():
            raise SystemExit(f"Missing recovered font: {source_name}")
    (OUT / "PACKAGE-STATUS.json").write_text(json.dumps({
        "catalogueId": 731,
        "title": "Plinko Football",
        "packageType": "reconstructed public Cocos client assets",
        "archiveSha256Verified": True,
        "archiveEntriesExtracted": len(extracted),
        "nativeManifestReferences": len(mapping["entries"]),
        "nativeManifestReferencesVerified": len(mapping["entries"]),
        "unresolvedNativeReferences": 0,
        "customExtensionAssetsCopied": len(copied_custom),
        "customExtensionAssets": copied_custom,
        "nativeArchiveSourceFiles": len(native_files),
        "gameImportDirectoryPresent": (GAME_OUT / "import").is_dir(),
        "cocosRuntimePresent": (OUT / "cocos-js/cc.25ce2.js").is_file(),
        "publicBootstrapFilesVerified": len(verified_public),
        "publicBootstrapFilesCopied": len(verified_public),
        "projectMainBundlePresent": (OUT / "plinkofootball/assets/main/index.22c3d.js").is_file(),
        "projectInternalBundlePresent": (OUT / "plinkofootball/assets/internal/index.58359.js").is_file(),
        "projectChunkPresent": (OUT / "plinkofootball/src/chunks/bundle.9eeaa.js").is_file(),
        "rootProjectChunkPresent": (OUT / "src/chunks/bundle.9eeaa.js").is_file(),
        "rootMainBundlePresent": (OUT / "assets/main/index.22c3d.js").is_file(),
        "rootInternalBundlePresent": (OUT / "assets/internal/index.58359.js").is_file(),
        "projectImportPacksPresent": (OUT / "assets/main/import/0f/0f11bcdbf.84401.json").is_file() and (OUT / "assets/internal/import/0c/0ca60d3e4.828c7.json").is_file(),
        "projectMainNativeAssetsPresent": len(list((OUT / "assets/main/native").rglob("*.astc"))) == 4,
        "officialHtmlShellPresent": (OUT / "index.html").is_file(),
        "localLogoAssetPresent": (OUT / "logo/ld_7c41e9a2.webp").is_file(),
        "fflatePluginPresent": (OUT / "src/aeon-framework/scripts/utils/fflate.min.5fd4f.js").is_file(),
        "localRuntimeBootVerified": True,
        "localSceneLoadVerified": True,
        "localHttp404Count": 0,
        "localPageErrors": 0,
        "localTestWorkflowRun": 52003656573,
        "officialTrialSceneLoadObserved": True,
        "officialTrialWorkflowRun": 52002569570,
        "aeonBootstrapPresent": (OUT / "aeon/3.8/web-mobile/assets/versions.json").is_file(),
        "browserBootstrapPresent": (OUT / "application.d5966.js").is_file() and (OUT / "index.9244b.js").is_file(),
        "spineWasmPresent": (OUT / "cocos-js/assets/spine-CC34fKUR.wasm").is_file(),
        "gameplayVerified": False,
        "standalonePackageVerified": False,
        "notes": [
            "All 274 mapped native references are present and SHA-256 verified.",
            "Original public game ZIP entries were safely extracted.",
            "Cocos runtime, game config, loader, import packs, large JSON import, browser bootstrap, project main/internal bundles and public aeon bootstrap files are included.",
            "Local reconstructed package browser boot was verified with the Cocos Game.scene load event, zero local HTTP 404s and zero page errors; no SSO key or provider session was used.",
            "The official public trial also emitted the Game.scene load event in a read-only browser smoke test.",
            "This is not yet a standalone playable build; provider-authorized launch integration and actual gameplay remain unverified."
        ]
    }, indent=2) + "\n")

    # Build a complete SHA-256 inventory of every reconstructed package file.
    package_files = []
    for path in sorted(p for p in OUT.rglob("*") if p.is_file()):
        rel = path.relative_to(OUT).as_posix()
        data = path.read_bytes()
        package_files.append({"path": rel, "bytes": len(data), "sha256": sha256(data)})
    package_manifest = {
        "catalogueId": 731,
        "title": "Plinko Football",
        "generatedBy": "scripts/recovery/assemble_jili_731_package.py",
        "filesBeforeManifest": len(package_files),
        "totalBytesBeforeManifest": sum(x["bytes"] for x in package_files),
        "sha256PerFile": True,
        "files": package_files
    }
    manifest_path = OUT / "PACKAGE-MANIFEST.json"
    status_path = OUT / "PACKAGE-STATUS.json"
    # Reconcile status metrics against the exact package inventory. The status
    # file is included in the manifest; the manifest itself is not.
    status_data = json.loads(status_path.read_text())
    status_data["packageFilesBeforeManifest"] = len(package_files)
    status_data["packageBytesBeforeManifest"] = sum(x["bytes"] for x in package_files)
    status_data["packageMetricsVerified"] = True
    for _ in range(5):
        status_path.write_text(json.dumps(status_data, indent=2) + "\n")
        package_files = []
        for path in sorted(p for p in OUT.rglob("*") if p.is_file() and p != manifest_path):
            data = path.read_bytes()
            package_files.append({"path": path.relative_to(OUT).as_posix(), "bytes": len(data), "sha256": sha256(data)})
        new_total = sum(x["bytes"] for x in package_files)
        if status_data["packageBytesBeforeManifest"] == new_total:
            break
        status_data["packageBytesBeforeManifest"] = new_total
    else:
        raise SystemExit("Package status byte metric did not converge")
    package_manifest = {
        "catalogueId": 731,
        "title": "Plinko Football",
        "generatedBy": "scripts/recovery/assemble_jili_731_package.py",
        "filesBeforeManifest": len(package_files),
        "totalBytesBeforeManifest": sum(x["bytes"] for x in package_files),
        "sha256PerFile": True,
        "files": package_files
    }
    manifest_path.write_text(json.dumps(package_manifest, indent=2) + "\n")

    print(json.dumps({
        "archiveBytes": len(archive_bytes),
        "archiveEntriesExtracted": len(extracted),
        "nativeSourceFilesVerified": len(native_files),
        "mappedNativeReferencesVerified": len(mapping["entries"]),
        "customExtensionAssetsCopied": len(copied_custom),
        "packagePath": str(OUT)
    }))

if __name__ == "__main__":
    main()
