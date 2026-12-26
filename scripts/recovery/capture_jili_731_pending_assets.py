#!/usr/bin/env python3
"""Capture candidate JILI 731 assets from the public trial page's real network requests.

Uses anonymous browser navigation and records only matching static responses.
No login, private API, wager, purchase, or access-control bypass.
Capture is intentionally hash- and size-gated; unverified bytes are never saved.
"""
from __future__ import annotations
import hashlib, json, re, time
from pathlib import Path
from urllib.parse import urlsplit
from playwright.sync_api import sync_playwright

TRIAL_URL = "https://jiligames.com/PlusTrial/731/en-US"
OUT = Path("recovery/731/recovered-native")
TARGETS = {
    "11cbea4fe": {"expected_ext": "png", "bytes": 27015, "sha256": "5166a9ce7ce940d1b17794995bca63281b541f8bc0761d3e5550b171599e2248"},
    "1205f7aee": {"expected_ext": "astc", "bytes": 1048592, "sha256": "10d429355148847d5371af3c394a6795838ee92b7def93159d4009b2aee9fac6"},
    "1a2449d44": {"expected_ext": "astc", "bytes": 395280, "sha256": "3d832eebf99c8dda3ac731069f51903bee2229337b74db8c7d7b18d58d75fd57"},
    "1dfe9860c": {"expected_ext": "astc", "bytes": 592816, "sha256": "3d3e6e569ef4c4fee4f4adcc3dfea9b8692ea038e0dac32ed5a80b1eeb99cd81"},
}
def main():
    OUT.mkdir(parents=True, exist_ok=True)
    found = {}
    errors = []
    def on_response(response):
        try:
            if response.status != 200: return
            url = response.url
            token = next((t for t in TARGETS if t in url), None)
            if not token or token in found: return
            body = response.body()
            meta = TARGETS[token]
            ext = Path(urlsplit(url).path).suffix.lower().lstrip(".")
            entry = {"token": token, "url": url, "http_status": response.status,
                     "content_type": response.headers.get("content-type", ""), "actual_extension": ext}
            digest = hashlib.sha256(body).hexdigest()
            if ext != meta["expected_ext"]:
                entry.update({"status":"extension_mismatch","bytes":len(body),"sha256":digest})
            elif len(body) != meta["bytes"]:
                entry.update({"status":"size_mismatch","bytes":len(body),"sha256":digest})
            elif digest != meta["sha256"]:
                entry.update({"status":"sha256_mismatch","bytes":len(body),"sha256":digest})
            elif ext == "astc" and body[:4] != bytes.fromhex("13aba15c"):
                entry.update({"status":"signature_mismatch","bytes":len(body),"sha256":digest})
            elif ext == "png" and not body.startswith(bytes.fromhex("89504e470d0a1a0a")):
                entry.update({"status":"signature_mismatch","bytes":len(body),"sha256":digest})
            else:
                filename = f"{token}.{ext}"
                dest = OUT / filename
                dest.write_bytes(body)
                entry.update({"status":"saved_and_verified","bytes":len(body),"sha256":digest,"repository_path":str(dest)})
            found[token] = entry
        except Exception as exc:
            errors.append({"url":response.url,"error":str(exc)[:300]})
    page_title = ""
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        context = browser.new_context(viewport={"width":1440,"height":900}, locale="en-US")
        page = context.new_page()
        page.on("response", on_response)
        try:
            page.goto(TRIAL_URL, wait_until="domcontentloaded", timeout=60000)
            page.wait_for_timeout(30000)
            page_title = page.title()
        except Exception as exc:
            errors.append({"stage":"navigation","error":str(exc)[:500]})
        finally:
            context.close()
            browser.close()
    report = {"catalogue_id":731,"title":"Plinko Football","trial_url":TRIAL_URL,
              "capture_method":"anonymous_public_browser_network_responses",
              "captured_at_utc":time.strftime("%Y-%m-%dT%H:%M:%SZ",time.gmtime()),
              "page_title":page_title,"assets":list(found.values()),
              "not_seen":[t for t in TARGETS if t not in found],
              "verified_count":sum(x["status"]=="saved_and_verified" for x in found.values()),
              "errors":errors,"limitations":["Only assets requested during this public trial-page visit are captured.","No authentication or access controls were bypassed.","Gameplay remains unverified."]}
    (OUT/"CAPTURE-REPORT-2026-12-26.json").write_text(json.dumps(report,indent=2,ensure_ascii=False)+"\n",encoding="utf-8")
    print(json.dumps({"page_title":page_title,"verified_count":report["verified_count"],"not_seen":report["not_seen"],"assets":report["assets"],"errors":errors[:5]},ensure_ascii=False))
if __name__=="__main__": main()
