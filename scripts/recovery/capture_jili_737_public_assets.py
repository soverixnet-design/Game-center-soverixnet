#!/usr/bin/env python3
"""Capture publicly served static client assets from JILI trial page 737.

This uses ordinary anonymous browser navigation only. It does not log in,
submit forms, call private APIs, or bypass access controls.
"""
from __future__ import annotations

import hashlib
import json
import mimetypes
import re
import time
from pathlib import Path
from urllib.parse import urlsplit

from playwright.sync_api import sync_playwright

TRIAL_URL = "https://jiligames.com/PlusTrial/737/en-US"
OUT = Path("recovery/737/live-capture")
MAX_FILE_BYTES = 20 * 1024 * 1024
MAX_TOTAL_BYTES = 75 * 1024 * 1024
STATIC_EXTS = {
    ".js", ".mjs", ".json", ".css", ".wasm", ".bin", ".plist",
    ".png", ".jpg", ".jpeg", ".webp", ".gif", ".svg", ".mp3",
    ".ogg", ".wav", ".mp4", ".webm", ".ttf", ".otf", ".woff",
    ".woff2", ".fnt", ".cconb", ".zip", ".atlas", ".skel",
}
SENSITIVE_QUERY_KEYS = {
    "token", "access_token", "authorization", "auth", "signature",
    "sig", "session", "sessionid", "sid", "jwt", "key",
}


def safe_relpath(url: str, body: bytes) -> tuple[str, str, str]:
    parts = urlsplit(url)
    host = re.sub(r"[^a-zA-Z0-9.-]", "_", parts.netloc.lower())
    raw_path = parts.path or "/"
    suffix = Path(raw_path).suffix.lower()
    query_keys = {k.lower() for k in re.findall(r"(?:^|&)([^=&]+)=", parts.query)}
    if query_keys & SENSITIVE_QUERY_KEYS:
        raise ValueError("sensitive_query_skipped")
    rel = raw_path.lstrip("/") or "index"
    rel = re.sub(r"[^a-zA-Z0-9._/-]", "_", rel)
    if parts.query:
        rel = f"{rel}.__q_{hashlib.sha256(parts.query.encode()).hexdigest()[:8]}"
    if not suffix:
        rel += ".asset"
    return host, rel, hashlib.sha256(body).hexdigest()


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    captured: list[dict] = []
    errors: list[dict] = []
    total_bytes = 0
    seen: set[str] = set()
    page_title = ""
    canvas_info = None

    def on_response(response) -> None:
        nonlocal total_bytes
        try:
            if response.status != 200:
                return
            url = response.url
            parts = urlsplit(url)
            if parts.scheme not in ("http", "https"):
                return
            headers = response.headers
            mime = headers.get("content-type", "").split(";", 1)[0].strip().lower()
            ext = Path(parts.path).suffix.lower()
            is_static = ext in STATIC_EXTS or mime.startswith((
                "application/javascript", "text/javascript", "application/json",
                "application/wasm", "application/octet-stream", "text/css",
                "image/", "audio/", "font/",
            ))
            if not is_static:
                return
            if "/api/" in parts.path.lower() or "/graphql" in parts.path.lower():
                return
            body = response.body()
            if not body or len(body) > MAX_FILE_BYTES:
                return
            host, rel, digest = safe_relpath(url, body)
            identity = f"{host}/{rel}"
            if identity in seen:
                return
            if total_bytes + len(body) > MAX_TOTAL_BYTES:
                errors.append({"url_path": parts.path, "error": "capture_total_limit_reached"})
                return
            destination = OUT / host / rel
            destination.parent.mkdir(parents=True, exist_ok=True)
            destination.write_bytes(body)
            seen.add(identity)
            total_bytes += len(body)
            captured.append({
                "host": host,
                "url_path": parts.path,
                "content_type": mime,
                "status": response.status,
                "bytes": len(body),
                "sha256": digest,
                "repository_path": str(destination).replace("\\", "/"),
            })
        except Exception as exc:
            errors.append({"url_host": urlsplit(response.url).netloc, "error": str(exc)[:300]})

    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        context = browser.new_context(
            viewport={"width": 1440, "height": 900},
            device_scale_factor=1,
            locale="en-US",
        )
        page = context.new_page()
        page.on("response", on_response)
        try:
            page.goto(TRIAL_URL, wait_until="domcontentloaded", timeout=90000)
            page.wait_for_timeout(60000)
            page_title = page.title()
            canvas_info = page.locator("canvas").evaluate_all(
                "(els) => els.map(e => ({width:e.width,height:e.height,rect:{w:e.getBoundingClientRect().width,h:e.getBoundingClientRect().height}}))"
            )
        except Exception as exc:
            errors.append({"stage": "navigation", "error": str(exc)[:500]})
        finally:
            context.close()
            browser.close()

    report = {
        "catalogue_id": 737,
        "title": "Jackpot Football",
        "trial_url": TRIAL_URL,
        "capture_method": "anonymous_public_browser_network_responses",
        "captured_at_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "page_title": page_title,
        "canvas_elements": canvas_info,
        "captured_count": len(captured),
        "captured_bytes": total_bytes,
        "captured": captured,
        "errors": errors,
        "limitations": [
            "Only static resources actually requested during this browser visit are captured.",
            "This does not prove every lazy-loaded or gameplay-only resource has been retrieved.",
            "No authentication or access controls were bypassed.",
            "Query strings are never written to the report or repository paths.",
        ],
    }
    (OUT / "LIVE-CAPTURE-REPORT.json").write_text(
        json.dumps(report, indent=2, ensure_ascii=False) + "\n",
        encoding="utf-8",
    )
    print(json.dumps({
        "captured_count": len(captured),
        "captured_bytes": total_bytes,
        "page_title": page_title,
        "canvas_elements": canvas_info,
        "errors": errors[:8],
    }, ensure_ascii=False))


if __name__ == "__main__":
    main()
