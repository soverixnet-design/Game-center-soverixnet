#!/usr/bin/env python3
"""Download and verify four publicly served JILI 731 native assets.

Anonymous GET only. No login, private API, wager, purchase, or access-control bypass.
"""
from __future__ import annotations
import hashlib, json, time
from pathlib import Path
import requests

BASE = "https://casino-wbgame.jiligames.com/plinkofootball/assets/"
OUT = Path("recovery/731/recovered-native")
FILES = [
    {"name":"11cbea4fe.c2852.webp","path":"native/11/11cbea4fe.c2852.webp","kind":"webp"},
    {"name":"1205f7aee.c9499.astc","path":"native/12/1205f7aee.c9499.astc","kind":"astc","bytes":1048592,"sha256":"10d429355148847d5371af3c394a6795838ee92b7def93159d4009b2aee9fac6"},
    {"name":"1a2449d44.590e5.astc","path":"native/1a/1a2449d44.590e5.astc","kind":"astc","bytes":395280,"sha256":"3d832eebf99c8dda3ac731069f51903bee2229337b74db8c7d7b18d58d75fd57"},
    {"name":"1dfe9860c.df534.astc","path":"native/1d/1dfe9860c.df534.astc","kind":"astc","bytes":592816,"sha256":"3d3e6e569ef4c4fee4f4adcc3dfea9b8692ea038e0dac32ed5a80b1eeb99cd81"},
]
def main():
    OUT.mkdir(parents=True, exist_ok=True)
    session=requests.Session()
    session.headers.update({"User-Agent":"Mozilla/5.0 (compatible; JILI-public-asset-recovery/1.0)"})
    report={"catalogue_id":731,"title":"Plinko Football","captured_at_utc":time.strftime("%Y-%m-%dT%H:%M:%SZ",time.gmtime()),"source_base":BASE,"method":"anonymous_public_http_get","assets":[],"limitations":["Public static assets only; no authenticated launch or gameplay verification."]}
    failed=0
    for item in FILES:
        url=BASE+item["path"]
        entry={"filename":item["name"],"url":url}
        try:
            r=session.get(url,timeout=(15,60))
            entry["http_status"]=r.status_code
            entry["content_type"]=r.headers.get("content-type","")
            if r.status_code != 200: raise RuntimeError(f"HTTP {r.status_code}")
            body=r.content
            if not body: raise RuntimeError("empty response")
            if len(body)>8*1024*1024: raise RuntimeError("file exceeds 8 MiB safety cap")
            if item["kind"]=="webp":
                if len(body)<12 or body[:4]!=b"RIFF" or body[8:12]!=b"WEBP":
                    raise RuntimeError("response is not a valid RIFF/WEBP signature")
            else:
                if len(body)<16 or body[:4]!=bytes.fromhex("13aba15c"):
                    raise RuntimeError("response is not an ASTC container (bad magic)")
                if len(body)!=item["bytes"]: raise RuntimeError(f"size mismatch: expected {item['bytes']}, got {len(body)}")
                digest=hashlib.sha256(body).hexdigest()
                if digest!=item["sha256"]: raise RuntimeError(f"SHA-256 mismatch: {digest}")
            digest=hashlib.sha256(body).hexdigest()
            dest=OUT/item["name"]
            dest.write_bytes(body)
            entry.update({"status":"saved_and_signature_verified","bytes":len(body),"sha256":digest,"repository_path":str(dest)})
        except Exception as exc:
            failed+=1
            entry.update({"status":"failed","error":str(exc)[:500]})
        report["assets"].append(entry)
        print(json.dumps(entry,ensure_ascii=False))
    report["verified_count"]=sum(x["status"]=="saved_and_signature_verified" for x in report["assets"])
    report["failed_count"]=failed
    (OUT/"CAPTURE-REPORT-2026-12-26.json").write_text(json.dumps(report,indent=2,ensure_ascii=False)+"\n",encoding="utf-8")
    print(json.dumps({"verified_count":report["verified_count"],"failed_count":failed}))
    if failed: raise SystemExit(1)
if __name__=="__main__": main()
