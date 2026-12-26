#!/usr/bin/env python3
"""Safely extract the already-preserved Jackpot Football Cocos ZIP.

Run from the repository root:
  python3 scripts/recovery/extract_jili_737_zip.py
"""
from __future__ import annotations
import hashlib
import json
from pathlib import Path, PurePosixPath
from zipfile import ZipFile

ROOT = Path(__file__).resolve().parents[1]
RECOVERY = ROOT / "recovery" / "737"
ARCHIVE = RECOVERY / "assets" / "game" / "game.2f8ed.zip"
INVENTORY = RECOVERY / "GAME-ZIP-ENTRY-INVENTORY.json"
OUTPUT = RECOVERY / "extracted"

def main() -> None:
    inventory = json.loads(INVENTORY.read_text(encoding="utf-8"))
    expected = {item["path"]: item for item in inventory["entries"]}
    if not ARCHIVE.is_file():
        raise SystemExit(f"Archive not found: {ARCHIVE}")
    with ZipFile(ARCHIVE) as archive:
        actual = {info.filename: info for info in archive.infolist() if not info.is_dir()}
        if set(actual) != set(expected):
            missing = sorted(set(expected) - set(actual))
            unexpected = sorted(set(actual) - set(expected))
            raise SystemExit(f"ZIP inventory mismatch; missing={missing}, unexpected={unexpected}")
        total = 0
        for name, item in expected.items():
            info = actual[name]
            if info.file_size != item["sizeBytes"]:
                raise SystemExit(f"Size mismatch for {name}: {info.file_size} != {item['sizeBytes']}")
            rel = PurePosixPath(name)
            if rel.is_absolute() or ".." in rel.parts:
                raise SystemExit(f"Unsafe archive path: {name}")
            target = OUTPUT.joinpath(*rel.parts)
            target.parent.mkdir(parents=True, exist_ok=True)
            payload = archive.read(info)
            if len(payload) != item["sizeBytes"]:
                raise SystemExit(f"Read-size mismatch for {name}")
            target.write_bytes(payload)
            item["extractedToRepository"] = True
            item["extractedPath"] = target.relative_to(ROOT).as_posix()
            item["sha256"] = hashlib.sha256(payload).hexdigest()
            total += len(payload)
    inventory["extractedEntryCount"] = len(expected)
    inventory["extractedBytes"] = total
    inventory["extractionVerified"] = True
    INVENTORY.write_text(json.dumps(inventory, indent=2) + "\n", encoding="utf-8")
    print(f"Extracted and size-verified {len(expected)} entries ({total} bytes) to {OUTPUT.relative_to(ROOT)}")

if __name__ == "__main__":
    main()
