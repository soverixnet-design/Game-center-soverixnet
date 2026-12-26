#!/usr/bin/env python3
"""Download the four publicly served JILI font binaries and verify their bytes.

Anonymous GET only. No login, private API, or access-control bypass.
"""
from __future__ import annotations
import hashlib, json, time
from pathlib import Path
from urllib.request import Request, urlopen

GAMES = {
    731: "plinkofootball",
    794: "chickendash3",
}
FONTS = [
    ("2f", "2f0d6b56-d779-424c-b90b-060eaf2afce4", "551f5", "bahnschrift.ttf"),
    ("62", "62f5d2cb-8a23-4b0e-b6f7-275477e64c8c", "5468e", "MyriadProBold.ttf"),
]
ROOT = Path("recovery")
VALID_TTF = (b"\x00\x01\x00\x00", b"OTTO", b"true", b"typ1")

def main() -> None:
    reports = []
    for game_id, slug in GAMES.items():
        out = ROOT / str(game_id) / "recovered-native"
        out.mkdir(parents=True, exist_ok=True)
        for prefix, uuid, version, filename in FONTS:
            url = f"https://casino-wbgame.jiligames.com/{slug}/assets/game/native/{prefix}/{uuid}.{version}/{filename}"
            req = Request(url, headers={"User-Agent": "Mozilla/5.0 (compatible; public-static-asset-audit/1.0)", "Accept": "*/*"})
            with urlopen(req, timeout=45) as response:
                body = response.read(8 * 1024 * 1024 + 1)
                status = response.status
                content_type = response.headers.get("Content-Type", "")
            if status != 200 or not body or len(body) > 8 * 1024 * 1024:
                raise RuntimeError(f"download failed or size invalid: game={game_id} file={filename} status={status} bytes={len(body)}")
            if not any(body.startswith(sig) for sig in VALID_TTF):
                raise RuntimeError(f"download is not a recognized TTF/OTF font: game={game_id} file={filename} head={body[:16].hex()}")
            target = out / filename
            target.write_bytes(body)
            reports.append({
                "gameId": game_id, "slug": slug, "sourceUrl": url,
                "repositoryPath": str(target).replace("\\", "/"),
                "status": status, "contentType": content_type,
                "bytes": len(body), "sha256": hashlib.sha256(body).hexdigest(),
                "fontSignature": body[:4].hex(),
            })
    manifest = {
        "generatedAtUtc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "method": "anonymous_public_https_get",
        "downloadedAndVerified": len(reports),
        "entries": reports,
        "limitations": ["Only the four named public font binaries are included.", "Gameplay remains unverified."]
    }
    (ROOT / "font-binary-capture-manifest-2026-12-26.json").write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"downloadedAndVerified": len(reports), "entries": reports}, indent=2))

if __name__ == "__main__":
    main()
