#!/usr/bin/env python3
"""Probe additional public Cocos native extensions for unresolved JILI 731 refs."""
import concurrent.futures, hashlib, json, re, time
from pathlib import Path
from urllib.request import Request, urlopen
from urllib.error import HTTPError, URLError

BASE="https://casino-wbgame.jiligames.com/plinkofootball/assets/game/native/"
MAPPING=Path("recovery/731/firecrawl-network/NATIVE-274-REFERENCE-MAPPING-2026-12-26.json")
OUT=Path("recovery/731/recovered-native/extended-probe")
EXTS=["cconb","prefab","mtl","material","wav","ogg","m4a","mp4","webm","ktx","ktx2","pvr","pkm","wasm","zip","dat","bytes","jpeg","gif","svg","fnt","otf","woff","woff2"]
UA="Mozilla/5.0 (compatible; JILI-public-asset-audit/1.0)"

def probe(item, ext):
    uid=item["decodedUuid"]; ver=str(item["version"])
    url=f"{BASE}{uid[:2]}/{uid}.{ver}.{ext}"
    req=Request(url,headers={"User-Agent":UA,"Accept":"*/*"})
    try:
        with urlopen(req,timeout=12) as r:
            body=r.read()
            status=r.status
            ctype=r.headers.get("Content-Type","")
        if status != 200 or len(body)<16: return None
        low=body[:512].lstrip().lower()
        if low.startswith((b"<!doctype html",b"<html",b"<?xml")) or b"404 not found" in low: return None
        # Reject obvious generic error bodies, but preserve binary and text payloads.
        digest=hashlib.sha256(body).hexdigest()
        dest=OUT/f'{uid}.{ver}.{ext}'
        dest.parent.mkdir(parents=True,exist_ok=True)
        dest.write_bytes(body)
        return {"index":item["index"],"uuid":item["uuid"],"decodedUuid":uid,"version":ver,"extension":ext,"url":url,"httpStatus":status,"contentType":ctype,"bytes":len(body),"sha256":digest,"path":str(dest),"status":"saved_public_candidate"}
    except (HTTPError,URLError,TimeoutError,OSError):
        return None

def main():
    m=json.loads(MAPPING.read_text())
    OUT.mkdir(parents=True,exist_ok=True)
    jobs=[(item,ext) for item in m.get("unresolvedEntries",[]) for ext in EXTS]
    found=[]
    with concurrent.futures.ThreadPoolExecutor(max_workers=16) as pool:
        futures=[pool.submit(probe,item,ext) for item,ext in jobs]
        for f in concurrent.futures.as_completed(futures):
            x=f.result()
            if x:
                found.append(x); print(json.dumps(x),flush=True)
    found.sort(key=lambda x:(x["index"],x["extension"]))
    report={"catalogue_id":731,"captured_at_utc":time.strftime("%Y-%m-%dT%H:%M:%SZ",time.gmtime()),"method":"anonymous_public_native_extension_probe","unresolved_input_count":len(m.get("unresolvedEntries",[])),"additional_extensions":EXTS,"candidate_requests":len(jobs),"saved_candidates":len(found),"assets":found,"limitations":["HTTP 200 and a non-HTML body do not by themselves prove the asset belongs to the expected runtime type.","Every candidate requires later format and UUID-row validation.","No authentication or access-control bypass; gameplay remains unverified."]}
    (OUT/"EXTENDED-PROBE-REPORT-2026-12-26.json").write_text(json.dumps(report,indent=2)+"\n")
    print(json.dumps({"candidate_requests":len(jobs),"saved_candidates":len(found)}),flush=True)
if __name__=="__main__": main()
