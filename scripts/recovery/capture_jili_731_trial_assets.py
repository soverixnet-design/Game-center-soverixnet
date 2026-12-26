#!/usr/bin/env python3
"""Download exact public Plinko Football native assets observed in a live trial capture.

Only exact observed URLs are used. Every payload is signature-checked and SHA-256
manifested before it is eligible for archival.
"""
from __future__ import annotations

import hashlib
import json
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "recovery/731/recovered-native"
MANIFEST = ROOT / "recovery/731/firecrawl-network/TRIAL-LAZY-ASSET-CAPTURE-2026-12-26.json"

ASSETS = [
    {
        "index": 286,
        "uuid": "11cbea4fe",
        "version": "c2852",
        "extension": "webp",
        "filename": "11cbea4fe.c2852.webp",
        "url": "https://casino-wbgame.jiligames.com/plinkofootball/assets/game/native/11/11cbea4fe.c2852.webp",
        "signature": "webp",
    },
    {
        "index": 287,
        "uuid": "1205f7aee",
        "version": "c9499",
        "extension": "astc",
        "filename": "1205f7aee.c9499.astc",
        "url": "https://casino-wbgame.jiligames.com/plinkofootball/assets/game/native/12/1205f7aee.c9499.astc",
        "signature": "astc",
    },
    {
        "index": 300,
        "uuid": "1a2449d44",
        "version": "590e5",
        "extension": "astc",
        "filename": "1a2449d44.590e5.astc",
        "url": "https://casino-wbgame.jiligames.com/plinkofootball/assets/game/native/1a/1a2449d44.590e5.astc",
        "signature": "astc",
    },
    {
        "index": 311,
        "uuid": "1dfe9860c",
        "version": "df534",
        "extension": "astc",
        "filename": "1dfe9860c.df534.astc",
        "url": "https://casino-wbgame.jiligames.com/plinkofootball/assets/game/native/1d/1dfe9860c.df534.astc",
        "signature": "astc",
    },
]

def validate(data: bytes, kind: str) -> None:
    if kind == "webp":
        if len(data) < 16 or data[:4] != b"RIFF" or data[8:12] != b"WEBP":
            raise ValueError("Payload does not have a valid RIFF/WEBP signature")
    elif kind == "astc":
        if len(data) < 16 or data[:4] != bytes.fromhex("13aba15c"):
            raise ValueError("Payload does not have the ASTC file signature")
    else:
        raise ValueError(f"Unsupported signature validator: {kind}")

def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    records = []
    for asset in ASSETS:
        request = urllib.request.Request(
            asset["url"],
            headers={"User-Agent": "Soverixnet-JILI-Recovery/1.0"},
        )
        with urllib.request.urlopen(request, timeout=45) as response:
            if response.status != 200:
                raise RuntimeError(f"HTTP {response.status}: {asset['url']}")
            data = response.read()
            content_type = response.headers.get("Content-Type", "")
        validate(data, asset["signature"])
        digest = hashlib.sha256(data).hexdigest()
        target = OUT / asset["filename"]
        target.write_bytes(data)
        records.append({
            **asset,
            "httpStatus": 200,
            "contentType": content_type,
            "bytes": len(data),
            "sha256": digest,
            "archivedPath": str(target.relative_to(ROOT)),
            "signatureVerified": True,
        })
        print(f"VERIFIED {asset['index']} {asset['filename']} {len(data)} bytes sha256={digest}")

    manifest = {
        "catalogueId": 731,
        "title": "Plinko Football",
        "capturedAt": "2026-12-26",
        "source": "Public trial lazy-load network capture; exact URLs observed in browser network responses.",
        "assetsDownloadedAndVerified": len(records),
        "sourceBytes": sum(item["bytes"] for item in records),
        "assets": records,
        "gameplayVerified": False,
    }
    MANIFEST.parent.mkdir(parents=True, exist_ok=True)
    MANIFEST.write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
    print(f"MANIFEST {MANIFEST.relative_to(ROOT)}")
    print(f"TOTAL {len(records)} assets / {manifest['sourceBytes']} bytes")

if __name__ == "__main__":
    main()
