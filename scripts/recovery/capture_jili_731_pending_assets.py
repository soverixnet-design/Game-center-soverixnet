#!/usr/bin/env python3
"""Download four publicly referenced JILI 731 static assets and verify exact hashes.

Only anonymous GET requests to the public game asset origin are made.
No login, private API, wager, purchase, or access-control bypass is used.
"""
from __future__ import annotations
import hashlib, json, time
from pathlib import Path
from urllib.request import Request, urlopen
from urllib.error import URLError, HTTPError

BASE = "https://casino-wbgame.jiligames.com/plinkofootball/assets/game/"
OUT = Path("recovery/731/recovered-native")
TARGETS = {
    "11cbea4fe": {"path":"native/11/11cbea4fe.c2852.png", "ext":"png", "bytes":27015, "sha256":"5166a9ce7ce940d1b17794995bca63281b541f8bc0761d3e5550b171599e2248"},
    "1205f7aee": {"path":"native/12/1205f7aee.c9499.astc", "ext":"astc", "bytes":1048592, "sha256":"10d429355148847d5371af3c394a6795838ee92b7def93159d4009b2aee9fac6"},
    "1a2449d44": {"path":"native/1a/1a2449d44.590e5.astc", "ext":"astc", "bytes":395280, "sha256":"3d832eebf99c8dda3ac731069f51903bee2229337b74db8c7d7b18d58d75fd57"},
    "1dfe9860c": {"path":"native/1d/1dfe9860c.df534.astc", "ext":"astc", "bytes":592816, "sha256":"3d3e6e569ef4c4fee4f4adcc3dfea9b8692ea038e0dac32ed5a80b1eeb99cd81"},
}
def main():
    OUT.mkdir(parents=True, exist_ok=True)
    results=[]
    for token, meta in TARGETS.items():
        url=BASE+meta["path"]
        entry={"token":token,"url":url}
        try:
            req=Request(url, headers={"User-Agent":"Mozilla/5.0 (compatible; JILI-Recovery/1.0)","Accept":"*/*"})
            with urlopen(req, timeout=25) as response:
                body=response.read()
                entry["http_status"]=response.status
                entry["content_type"]=response.headers.get("Content-Type","")
            digest=hashlib.sha256(body).hexdigest()
            entry.update({"bytes":len(body),"sha256":digest})
            if len(body)!=meta["bytes"]: entry["status"]="size_mismatch"
            elif digest!=meta["sha256"]: entry["status"]="sha256_mismatch"
            elif meta["ext"]=="astc" and body[:4]!=bytes.fromhex("13aba15c"): entry["status"]="signature_mismatch"
            elif meta["ext"]=="png" and not body.startswith(bytes.fromhex("89504e470d0a1a0a")): entry["status"]="signature_mismatch"
            else:
                dest=OUT/(token+"."+meta["ext"])
                dest.write_bytes(body)
                entry.update({"status":"saved_and_verified","repository_path":str(dest)})
        except HTTPError as exc:
            entry.update({"status":"http_error","http_status":exc.code,"error":str(exc)[:300]})
        except (URLError, TimeoutError, OSError) as exc:
            entry.update({"status":"download_error","error":str(exc)[:300]})
        results.append(entry)
        print(json.dumps(entry,ensure_ascii=False),flush=True)
    report={"catalogue_id":731,"title":"Plinko Football","capture_method":"anonymous_public_static_asset_GET","captured_at_utc":time.strftime("%Y-%m-%dT%H:%M:%SZ",time.gmtime()),"assets":results,"verified_count":sum(x["status"]=="saved_and_verified" for x in results),"limitations":["Only public static assets are requested.","No authentication or access controls are bypassed.","Gameplay remains unverified."]}
    (OUT/"CAPTURE-REPORT-2026-12-26.json").write_text(json.dumps(report,indent=2,ensure_ascii=False)+"\n",encoding="utf-8")
    print(json.dumps({"verified_count":report["verified_count"],"assets":results},ensure_ascii=False),flush=True)
if __name__=="__main__": main()
