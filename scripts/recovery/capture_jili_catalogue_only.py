#!/usr/bin/env python3
"""Capture only publicly listed JILI catalogue images for one catalogue-only entry."""
import hashlib, json, os, re
from pathlib import Path
from urllib.request import Request, urlopen
from urllib.error import HTTPError, URLError

TRACKER=Path("data/jili-recovery-status.json")
OUT=Path("recovery/catalogue-only")
SLOT=int(os.getenv("JILI_CATALOGUE_SLOT","0"))
MAX_BYTES=8*1024*1024

def main():
    data=json.loads(TRACKER.read_text(encoding="utf-8"))
    games=[g for g in data.get("games",[]) if not g.get("trialRoute")]
    if SLOT<0 or SLOT>=len(games): raise SystemExit(f"invalid catalogue-only slot: {SLOT}")
    g=games[SLOT]; gid=str(g["catalogueId"]); dest=OUT/gid; dest.mkdir(parents=True,exist_ok=True)
    saved=[]; errors=[]
    for label,key in (("cover","coverUrl"),("intro","introImageUrl")):
        url=g.get(key)
        if not url: errors.append(label+": missing public URL"); continue
        try:
            req=Request(url,headers={"User-Agent":"Mozilla/5.0 (compatible; JILI-Public-Catalogue-Asset-Capture/1.0)","Accept":"image/png,image/*;q=0.9,*/*;q=0.5"})
            with urlopen(req,timeout=20) as r:
                if r.status!=200: raise RuntimeError(f"HTTP {r.status}")
                mime=r.headers.get("Content-Type","").split(";",1)[0].lower()
                body=r.read(MAX_BYTES+1)
            if len(body)>MAX_BYTES: raise RuntimeError("asset exceeds size limit")
            if not mime.startswith("image/") or not body.startswith(b"\x89PNG\r\n\x1a\n"):
                raise RuntimeError(f"unexpected image content: {mime}")
            name=f"{label}.png"; (dest/name).write_bytes(body)
            saved.append({"name":name,"bytes":len(body),"sha256":hashlib.sha256(body).hexdigest(),"source_url":url})
        except (HTTPError,URLError,TimeoutError,ValueError,RuntimeError) as e:
            errors.append(label+": "+str(e)[:200])
    report={"catalogue_id":int(gid),"title":g.get("title"),"slot":SLOT,"capture_method":"anonymous_public_catalogue_image_urls","captured_count":len(saved),"captured":saved,"errors":errors,"game_package_verified":False,"gameplay_verified":False,"notes":"Only public catalogue cover/intro images are captured. No game code, private API, authentication, or gameplay assets are accessed."}
    (dest/"CAPTURE-REPORT.json").write_text(json.dumps(report,indent=2,ensure_ascii=False)+"\n",encoding="utf-8")
    print(json.dumps(report,ensure_ascii=False))
    if not saved: raise SystemExit("no public catalogue images captured")

if __name__=="__main__": main()
