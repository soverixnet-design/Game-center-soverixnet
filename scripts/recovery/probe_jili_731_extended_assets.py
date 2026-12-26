#!/usr/bin/env python3
"""Probe alternate Cocos native URL layouts using live config assetPath hashes."""
import concurrent.futures, hashlib, json, time
from pathlib import Path
from urllib.request import Request, urlopen
from urllib.error import HTTPError, URLError

BASE="https://casino-wbgame.jiligames.com/plinkofootball/assets/game/"
MAPPING=Path("recovery/731/firecrawl-network/NATIVE-274-REFERENCE-MAPPING-2026-12-26.json")
CONFIG=Path("recovery/731/assets/game/config.a8fda.json")
OUT=Path("recovery/731/recovered-native/hashed-path-probe")
EXTS=["json","bin","atlas","txt","xml","plist","fnt","png","jpg","webp","astc","skel","cconb","prefab","mtl","material","wav","ogg","m4a","mp4","webm","ktx","ktx2","pvr","pkm","wasm","zip","dat","bytes","jpeg","gif","svg","otf","woff","woff2"]
UA="Mozilla/5.0 (compatible; JILI-public-asset-audit/1.1)"

def candidates(item):
    uuid=item["decodedUuid"]; ver=str(item["version"])
    hashed=(item.get("assetPath") or [None])[0]
    names=[("uuid",uuid)]
    if hashed and hashed != uuid: names.append(("assetPathHash",hashed))
    seen=set()
    for label,name in names:
        pref=name[:2]
        layouts=[
            f"native/{pref}/{name}.{ver}.{{ext}}",
            f"native/{name}.{ver}.{{ext}}",
            f"native/{pref}/{name}.{{ext}}",
            f"native/{name}.{{ext}}",
            f"native/{name}/{name}.{ver}.{{ext}}",
        ]
        for layout in layouts:
            for ext in EXTS:
                path=layout.format(ext=ext)
                if path not in seen:
                    seen.add(path)
                    yield label,path,ext

def probe(item, label, path, ext):
    url=BASE+path
    req=Request(url,headers={"User-Agent":UA,"Accept":"*/*"})
    try:
        with urlopen(req,timeout=10) as r:
            body=r.read()
            status=r.status
            ctype=r.headers.get("Content-Type","")
        if status != 200 or len(body)<16: return None
        low=body[:512].lstrip().lower()
        if low.startswith((b"<!doctype html",b"<html",b"<?xml")) or b"404 not found" in low: return None
        digest=hashlib.sha256(body).hexdigest()
        dest=OUT/f'{item["index"]:03d}-{item["decodedUuid"]}.{ext}'
        dest.parent.mkdir(parents=True,exist_ok=True)
        dest.write_bytes(body)
        return {"index":item["index"],"uuid":item["uuid"],"decodedUuid":item["decodedUuid"],"version":item["version"],"assetPath":item.get("assetPath"),"nameSource":label,"url":url,"extension":ext,"httpStatus":status,"contentType":ctype,"bytes":len(body),"sha256":digest,"path":str(dest),"status":"unclassified_public_candidate"}
    except (HTTPError,URLError,TimeoutError,OSError):
        return None

def main():
    m=json.loads(MAPPING.read_text())
    c=json.loads(CONFIG.read_text())
    rows=[]
    for item in m.get("unresolvedEntries",[]):
        path=item.get("assetPath") or []
        type_name=c.get("types",[])[path[1]] if len(path)>1 and isinstance(path[1],int) and path[1]<len(c.get("types",[])) else None
        item=dict(item); item["configType"]=type_name
        rows.append(item)
    jobs=[]
    for item in rows:
        for label,path,ext in candidates(item):
            jobs.append((item,label,path,ext))
    found=[]
    with concurrent.futures.ThreadPoolExecutor(max_workers=24) as pool:
        futures=[pool.submit(probe,*job) for job in jobs]
        for f in concurrent.futures.as_completed(futures):
            x=f.result()
            if x:
                found.append(x); print(json.dumps(x),flush=True)
    found.sort(key=lambda x:(x["index"],x["url"]))
    report={"catalogue_id":731,"captured_at_utc":time.strftime("%Y-%m-%dT%H:%M:%SZ",time.gmtime()),"method":"anonymous_public_cocos_hashed_asset_path_probe","unresolved_input_count":len(rows),"candidate_requests":len(jobs),"extensions":EXTS,"path_layouts":["native/{prefix}/{name}.{version}.{ext}","native/{name}.{version}.{ext}","native/{prefix}/{name}.{ext}","native/{name}.{ext}","native/{name}/{name}.{version}.{ext}"],"saved_candidates":len(found),"assets":found,"limitations":["HTTP 200 and a non-HTML body do not prove the payload matches its UUID/type row.","Candidates require Cocos type/signature and UUID mapping validation before counting as recovered.","Only public unauthenticated GET requests were made; no access controls bypassed. Gameplay remains unverified."]}
    OUT.mkdir(parents=True,exist_ok=True)
    (OUT/"HASHED-PATH-PROBE-REPORT-2026-12-26.json").write_text(json.dumps(report,indent=2)+"\n")
    print(json.dumps({"candidate_requests":len(jobs),"saved_candidates":len(found)}),flush=True)
if __name__=="__main__": main()
