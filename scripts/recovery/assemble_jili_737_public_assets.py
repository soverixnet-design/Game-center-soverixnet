#!/usr/bin/env python3
"""Assemble already-recovered, publicly served JILI 737 client resources.

No network access, credentials, launch tokens, or provider APIs are used.
Every Base64 archive is CRC-tested before safe extraction. The output is a
recovery bundle, not a standalone playable build or server implementation.
"""
from __future__ import annotations
import base64, hashlib, json, shutil, zipfile
from pathlib import Path, PurePosixPath

ROOT = Path(__file__).resolve().parents[2]
REC = ROOT / "recovery" / "737"
BIN = REC / "binaries"
WORK = ROOT / "dist" / "jili-737-public-client-assets"
OUT = ROOT / "dist" / "JILI-737-public-client-assets.zip"
ARCHIVES = [
"game-2f8ed-original-2026-12-26.zip.b64",
"jili-737-main-native-assets-2026-12-26.zip.b64",
"jili-737-main-native-astc-2026-12-26.zip.b64",
"jili-737-public-import-assets-part-1-2026-12-26.zip.b64",
"jili-737-public-import-assets-part-2-2026-12-26.zip.b64",
"jili-737-public-import-assets-part-3-2026-12-26.zip.b64",
"jili-737-public-loaded-assets-part-1-2026-12-26.zip.b64",
"jili-737-public-loaded-assets-part-2-2026-12-26.zip.b64",
"jili-737-public-loaded-assets-part-3-2026-12-26.zip.b64",
"jili-737-public-native-assets-final-2026-12-26.zip.b64",
"jili-737-public-native-assets-part-1-2026-12-26.zip.b64",
"jili-737-public-native-assets-part-2-2026-12-26.zip.b64",
"jili-737-public-native-assets-part-3a-2026-12-26.zip.b64",
"jili-737-public-native-assets-part-3b-2026-12-26.zip.b64",
"jili-737-public-native-assets-part-4-2026-12-26.zip.b64",
"jili-737-runtime-bootstrap-2026-12-26.zip.b64",

]
INCLUDE_DIRS = [
"assets", "extracted", "runtime-assets", "firecrawl-capture",
"firecrawl-network", "public-bootstrap", "live-capture",
]
def sha(b: bytes) -> str: return hashlib.sha256(b).hexdigest()
def safe_name(name: str) -> PurePosixPath:
    p = PurePosixPath(name)
    if p.is_absolute() or ".." in p.parts:
        raise ValueError(f"unsafe archive path: {name}")
    return p
def main():
    if WORK.exists(): shutil.rmtree(WORK)
    WORK.mkdir(parents=True)
    manifest = {"gameId":737,"title":"Jackpot Football",
      "captureScope":"Previously recovered public static client assets only",
      "archives":[],"extractedEntries":[],"includedFiles":[],
      "limitations":["Not a standalone playable build.",
      "Does not contain provider server source, authoritative RNG, wallet settlement, or launch integration.",
      "Only resources already present in this repository are packaged."]}
    # The standalone Spine WASM is Base64, not a ZIP archive; preserve it directly.
    wasm_b64 = BIN / "spine-CC34fKUR-2026-12-26.wasm.b64"
    if wasm_b64.is_file():
        payload = base64.b64decode(wasm_b64.read_text(encoding="ascii"), validate=True)
        target = WORK / "recovered-archives" / "spine-CC34fKUR.wasm"
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(payload)
        manifest["archives"].append({"name": wasm_b64.name, "status": "decoded_wasm", "bytes": len(payload), "sha256": sha(payload)})
    for name in ARCHIVES:
        src = BIN / name
        if not src.is_file():
            manifest["archives"].append({"name":name,"status":"missing"})
            continue
        raw = base64.b64decode(src.read_text(encoding="ascii"), validate=True)
        zpath = WORK / "_source_archives" / name[:-4]
        zpath.parent.mkdir(parents=True, exist_ok=True)
        zpath.write_bytes(raw)
        with zipfile.ZipFile(zpath) as z:
            bad = z.testzip()
            if bad: raise SystemExit(f"CRC failure in {name}: {bad}")
            entries=[]
            for info in z.infolist():
                if info.is_dir(): continue
                rel=safe_name(info.filename)
                dest=WORK / "recovered-archives" / name[:-4] / Path(*rel.parts)
                dest.parent.mkdir(parents=True, exist_ok=True)
                payload=z.read(info)
                dest.write_bytes(payload)
                rec={"archive":name,"path":str(dest.relative_to(WORK)),
                     "bytes":len(payload),"sha256":sha(payload)}
                entries.append(rec); manifest["extractedEntries"].append(rec)
        manifest["archives"].append({"name":name,"zipBytes":len(raw),
           "zipSha256":sha(raw),"entries":len(entries),"crcVerified":True})
    for dirname in INCLUDE_DIRS:
        src=REC/dirname
        if not src.exists(): continue
        for f in src.rglob("*"):
            if f.is_file():
                rel=f.relative_to(REC)
                dest=WORK/"repository-files"/rel
                dest.parent.mkdir(parents=True,exist_ok=True)
                shutil.copy2(f,dest)
    # Include top-level audit and recovery status records.
    for pattern in ["*.json","*.md"]:
        for f in REC.glob(pattern):
            dest=WORK/"repository-files"/f.name
            dest.parent.mkdir(parents=True,exist_ok=True)
            shutil.copy2(f,dest)
    files=sorted(p for p in WORK.rglob("*") if p.is_file() and p.name!="PACKAGE-MANIFEST.json")
    for f in files:
        b=f.read_bytes()
        manifest["includedFiles"].append({"path":str(f.relative_to(WORK)),"bytes":len(b),"sha256":sha(b)})
    (WORK/"PACKAGE-MANIFEST.json").write_text(json.dumps(manifest,indent=2)+"\n",encoding="utf-8")
    OUT.parent.mkdir(parents=True,exist_ok=True)
    if OUT.exists(): OUT.unlink()
    with zipfile.ZipFile(OUT,"w",compression=zipfile.ZIP_DEFLATED,compresslevel=6) as z:
        for f in sorted(p for p in WORK.rglob("*") if p.is_file()):
            z.write(f,f.relative_to(WORK).as_posix())
    with zipfile.ZipFile(OUT) as z:
        bad=z.testzip()
        if bad: raise SystemExit(f"output CRC failure: {bad}")
    report={"output":str(OUT.relative_to(ROOT)),"zipBytes":OUT.stat().st_size,
      "zipSha256":sha(OUT.read_bytes()),"sourceArchives":len(manifest["archives"]),
      "archivesCrcVerified":sum(x.get("crcVerified",False) for x in manifest["archives"]),
      "extractedEntries":len(manifest["extractedEntries"]),
      "includedFiles":len(manifest["includedFiles"]),"limitations":manifest["limitations"]}
    (WORK/"BUILD-REPORT.json").write_text(json.dumps(report,indent=2)+"\n",encoding="utf-8")
    print(json.dumps(report,indent=2))
if __name__=="__main__": main()

# Workflow refresh 2026-12-27: build verified public asset bundle.
\n# Fixed: standalone Spine WASM is decoded as a binary, not opened as ZIP.\n