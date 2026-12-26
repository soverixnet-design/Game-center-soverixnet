#!/usr/bin/env python3
"""Probe Cocos Creator native URLs with nested native-name segments for JILI 731."""
import concurrent.futures, hashlib, json, time
from pathlib import Path
from urllib.request import Request, urlopen
from urllib.error import HTTPError, URLError

BASE="https://casino-wbgame.jiligames.com/plinkofootball/assets/game/"
MAPPING=Path("recovery/731/firecrawl-network/NATIVE-274-REFERENCE-MAPPING-2026-12-26.json")
OUT=Path("recovery/731/recovered-native/nested-native-name-probe")
EXTS=["png","astc","webp","jpg","jpeg","skel","atlas","plist","fnt","ttf","otf","woff","json","bin","dat","bytes","wav","ogg","mp3","mp4","ktx","ktx2","pvr","pkm"]
UA="Mozilla/5.0 (compatible; JILI-public-asset-audit/1.3)"

def jobs_for(item):
    uuid=item["uuid"]; decoded=item["decodedUuid"].replace("-","")
    version=str(item["version"]); token=(item.get("assetPath") or [None])[0]
    names=[]
    for label,name in [("decodedUuid",decoded),("compressedUuid",uuid)]:
        if name and (label,name) not in names: names.append((label,name))
    seen=set()
    for label,name in names:
        prefix=name[:2]
        stems=[f"native/{prefix}/{name}.{version}/{token}" if token else None]
        if token:
            stems += [f"native/{prefix}/{name}.{version}/{token}.{ext}" for ext in EXTS]
        for path in stems:
            if path and path not in seen:
                seen.add(path); yield label,path

def probe(item,label,path):
    url=BASE+path
    req=Request(url,headers={"User-Agent":UA,"Accept":"*/*"})
    try:
        with urlopen(req,timeout=8) as r:
            body=r.read(); status=r.status; ctype=r.headers.get("Content-Type","")
        if status!=200 or len(body)<16: return None
        head=body[:512].lstrip().lower()
        if head.startswith((b"<!doctype html",b"<html",b"<?xml")) or b"404 not found" in head: return None
        ext=path.rsplit(".",1)[-1] if "." in path.rsplit("/",1)[-1] else "noext"
        dest=OUT/f'{item["index"]:03d}-{item["decodedUuid"]}.{ext}'
        dest.parent.mkdir(parents=True,exist_ok=True); dest.write_bytes(body)
        return {"index":item["index"],"uuid":item["uuid"],"decodedUuid":item["decodedUuid"],"version":version_of(item),"assetPath":item.get("assetPath"),"nameSource":label,"url":url,"extension":ext,"httpStatus":status,"contentType":ctype,"bytes":len(body),"sha256":hashlib.sha256(body).hexdigest(),"path":str(dest),"status":"unclassified_public_candidate"}
    except (HTTPError,URLError,TimeoutError,OSError):
        return None

def version_of(item): return item["version"]

def main():
    mapping=json.loads(MAPPING.read_text())
    rows=[x for x in mapping.get("unresolvedEntries",[]) if int(x.get("index",-1))<274]
    jobs=[(item,label,path) for item in rows for label,path in jobs_for(item)]
    found=[]
    with concurrent.futures.ThreadPoolExecutor(max_workers=24) as pool:
        futures=[pool.submit(probe,*job) for job in jobs]
        for f in concurrent.futures.as_completed(futures):
            result=f.result()
            if result: found.append(result); print(json.dumps(result),flush=True)
    found.sort(key=lambda x:(x["index"],x["url"]))
    report={"catalogue_id":731,"title":"Plinko Football","captured_at_utc":time.strftime("%Y-%m-%dT%H:%M:%SZ",time.gmtime()),"method":"anonymous_public_cocos_nested_native_name_probe","unresolved_input_count":len(rows),"candidate_requests":len(jobs),"extensions":EXTS,"saved_candidates":len(found),"assets":found,"limitations":["HTTP 200 and a non-HTML body do not prove UUID/type match.","Candidates require Cocos signature and exact UUID/version mapping before counting as recovered.","Only public unauthenticated GET requests were made; no access controls bypassed. Gameplay remains unverified."]}
    OUT.mkdir(parents=True,exist_ok=True)
    (OUT/"NESTED-NATIVE-NAME-PROBE-REPORT-2026-12-26.json").write_text(json.dumps(report,indent=2)+"\n")
    print(json.dumps({"candidate_requests":len(jobs),"saved_candidates":len(found)}),flush=True)
if __name__=="__main__": main()
