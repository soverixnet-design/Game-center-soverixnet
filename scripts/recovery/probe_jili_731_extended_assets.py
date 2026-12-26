#!/usr/bin/env python3
"""Probe short Cocos native filenames and extensionless public paths for JILI 731."""
import concurrent.futures, hashlib, json, time
from pathlib import Path
from urllib.request import Request, urlopen
from urllib.error import HTTPError, URLError

BASE="https://casino-wbgame.jiligames.com/plinkofootball/assets/game/"
MAPPING=Path("recovery/731/firecrawl-network/NATIVE-274-REFERENCE-MAPPING-2026-12-26.json")
OUT=Path("recovery/731/recovered-native/short-name-probe")
EXTS=["json","bin","atlas","txt","xml","plist","fnt","png","jpg","webp","astc","skel","cconb","prefab","mtl","material","wav","ogg","mp3","m4a","mp4","webm","ktx","ktx2","pvr","pkm","wasm","zip","dat","bytes","jpeg","gif","svg","otf","woff","woff2"]
UA="Mozilla/5.0 (compatible; JILI-public-asset-audit/1.2)"

def build_jobs(item):
    uuid=item["uuid"]; decoded=item["decodedUuid"]; ver=str(item["version"])
    hashed=(item.get("assetPath") or [None])[0]
    names=[]
    for label,name in [("assetPathHash",hashed),("compressedUuidPrefix",uuid[:9]),("decodedUuidPrefix",decoded.replace("-","")[:9])]:
        if name and (label,name) not in names: names.append((label,name))
    seen=set()
    for label,name in names:
        prefix=name[:2]
        stems=[
            f"native/{prefix}/{name}.{ver}",
            f"native/{name}.{ver}",
            f"native/{prefix}/{name}",
            f"native/{name}",
            f"native/{prefix}/{name}.{ver}.{{ext}}",
            f"native/{name}.{ver}.{{ext}}",
            f"native/{prefix}/{name}.{{ext}}",
            f"native/{name}.{{ext}}",
        ]
        for stem in stems:
            paths=[stem] if "{ext}" not in stem else [stem.format(ext=e) for e in EXTS]
            for path in paths:
                if path not in seen:
                    seen.add(path)
                    yield label,path

def probe(item,label,path):
    url=BASE+path
    req=Request(url,headers={"User-Agent":UA,"Accept":"*/*"})
    try:
        with urlopen(req,timeout=6) as r:
            body=r.read()
            status=r.status
            ctype=r.headers.get("Content-Type","")
        if status != 200 or len(body)<16: return None
        low=body[:512].lstrip().lower()
        if low.startswith((b"<!doctype html",b"<html",b"<?xml")) or b"404 not found" in low: return None
        digest=hashlib.sha256(body).hexdigest()
        ext=path.rsplit(".",1)[-1] if "." in path.rsplit("/",1)[-1] else "noext"
        dest=OUT/f'{item["index"]:03d}-{item["decodedUuid"]}.{ext}'
        dest.parent.mkdir(parents=True,exist_ok=True)
        dest.write_bytes(body)
        return {"index":item["index"],"uuid":item["uuid"],"decodedUuid":item["decodedUuid"],"version":item["version"],"assetPath":item.get("assetPath"),"nameSource":label,"url":url,"extension":ext,"httpStatus":status,"contentType":ctype,"bytes":len(body),"sha256":digest,"path":str(dest),"status":"unclassified_public_candidate"}
    except (HTTPError,URLError,TimeoutError,OSError):
        return None

def main():
    m=json.loads(MAPPING.read_text())
    rows=[x for x in m.get("unresolvedEntries",[]) if int(x.get("index",-1))<274]
    jobs=[(item,label,path) for item in rows for label,path in build_jobs(item)]
    found=[]
    with concurrent.futures.ThreadPoolExecutor(max_workers=32) as pool:
        futures=[pool.submit(probe,*job) for job in jobs]
        for f in concurrent.futures.as_completed(futures):
            x=f.result()
            if x:
                found.append(x); print(json.dumps(x),flush=True)
    found.sort(key=lambda x:(x["index"],x["url"]))
    report={"catalogue_id":731,"captured_at_utc":time.strftime("%Y-%m-%dT%H:%M:%SZ",time.gmtime()),"method":"anonymous_public_cocos_short_uuid_hashed_path_and_extensionless_probe","unresolved_input_count":len(rows),"candidate_requests":len(jobs),"extensions":EXTS,"saved_candidates":len(found),"assets":found,"limitations":["HTTP 200 and a non-HTML body do not prove the payload matches its UUID/type row.","Candidates require Cocos type/signature and UUID mapping validation before counting as recovered.","Only public unauthenticated GET requests were made; no access controls bypassed. Gameplay remains unverified."]}
    OUT.mkdir(parents=True,exist_ok=True)
    (OUT/"SHORT-NAME-PROBE-REPORT-2026-12-26.json").write_text(json.dumps(report,indent=2)+"\n")
    print(json.dumps({"candidate_requests":len(jobs),"saved_candidates":len(found)}),flush=True)
if __name__=="__main__": main()
