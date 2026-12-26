#!/usr/bin/env python3
"""Anonymous, non-interactive JILI public trial shell/static-asset discovery."""
from __future__ import annotations
import hashlib, json, os, re, urllib.request
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urljoin, urlsplit, urlunsplit

TRACKER=Path("data/jili-recovery-status.json")
OUT=Path("recovery/discovered-trials")
MAX_FILE=10*1024*1024
MAX_GAME=15*1024*1024
MAX_TOTAL=60*1024*1024
EXTS={".js",".mjs",".json",".css",".wasm",".bin",".plist",".png",".jpg",".jpeg",".webp",".gif",".svg",".mp3",".ogg",".wav",".mp4",".webm",".ttf",".otf",".woff",".woff2",".fnt",".cconb",".zip",".atlas",".skel"}
MIMES=("application/javascript","text/javascript","application/json","application/wasm","application/octet-stream","text/css","image/","audio/","font/")
SENSITIVE={"token","access_token","authorization","auth","signature","sig","session","sessionid","sid","jwt","key"}
class Refs(HTMLParser):
    def __init__(self): super().__init__(); self.refs=[]
    def handle_starttag(self,tag,attrs):
        a=dict(attrs)
        for k in ("src","href"):
            if a.get(k): self.refs.append(a[k])
def safe_url(url):
    u=urlsplit(url)
    if u.scheme not in ("http","https") or not u.netloc or "/api/" in u.path.lower() or "/graphql" in u.path.lower(): return False
    return not ({x.lower() for x in re.findall(r"(?:^|&)([^=&]+)=",u.query)} & SENSITIVE)
def public_final_url(url):
    p=urlsplit(url)
    clean_path=p.path.split("&",1)[0]
    return urlunsplit((p.scheme,p.netloc,clean_path,"",""))
def get(url):
    req=urllib.request.Request(url,headers={"User-Agent":"Mozilla/5.0 (compatible; JILI-Public-Recovery/1.0)","Accept":"*/*"})
    with urllib.request.urlopen(req,timeout=12) as r:
        status=r.status; final=r.geturl(); mime=r.headers.get("Content-Type","").split(";",1)[0].lower(); body=r.read(MAX_FILE+1)
    return status,final,mime,(None if len(body)>MAX_FILE else body)
def main():
    data=json.loads(TRACKER.read_text(encoding="utf-8"))
    games=[g for g in data.get("games",[]) if not g.get("trialRoute")]
    n=max(1,int(os.getenv("JILI_DISCOVERY_SHARDS","241"))); shard=int(os.getenv("JILI_DISCOVERY_SHARD","0"))
    games=[g for i,g in enumerate(games) if i%n==shard]
    OUT.mkdir(parents=True,exist_ok=True); total=0; results=[]
    for g in games:
        gid=str(g["catalogueId"]); trial=f"https://jiligames.com/PlusTrial/{gid}/en-US"
        errs=[]; saved=[]; title=""; status=None; final_url=trial; page_bytes=0
        folder=OUT/gid
        try:
            status,final_url,mime,html=get(trial)
            if html is None: raise ValueError("trial HTML exceeds size limit")
            doc=html.decode("utf-8","replace")
            m=re.search(r"<title[^>]*>(.*?)</title>",doc,re.I|re.S)
            if m: title=re.sub(r"\s+"," ",re.sub(r"<[^>]+>","",m.group(1))).strip()[:200]
            parser=Refs(); parser.feed(doc); refs=[]
            for raw in parser.refs:
                u=urljoin(final_url,raw)
                if safe_url(u) and Path(urlsplit(u).path).suffix.lower() in EXTS and u not in refs: refs.append(u)
            candidates=[(final_url,html,mime or "text/html")]
            for u in refs[:100]:
                if total+page_bytes>=MAX_TOTAL or page_bytes>=MAX_GAME: break
                try:
                    st,fu,mt,body=get(u)
                    if st==200 and body and (Path(urlsplit(fu).path).suffix.lower() in EXTS or mt.startswith(MIMES)): candidates.append((fu,body,mt))
                except Exception as e: errs.append("asset "+u[:140]+": "+str(e)[:100])
            for u,body,mt in candidates:
                if len(body)>MAX_FILE or page_bytes+len(body)>MAX_GAME or total+len(body)>MAX_TOTAL: continue
                p=urlsplit(u); host=re.sub(r"[^a-zA-Z0-9.-]","_",p.netloc.lower())
                rel=re.sub(r"[^a-zA-Z0-9._/-]","_",p.path.lstrip("/") or "index")
                if not Path(rel).suffix: rel+=".html" if mt.startswith("text/html") else ".asset"
                if p.query: rel+=".__q_"+hashlib.sha256(p.query.encode()).hexdigest()[:8]
                dest=folder/host/rel; dest.parent.mkdir(parents=True,exist_ok=True); dest.write_bytes(body)
                saved.append({"host":host,"url_path":p.path,"content_type":mt,"bytes":len(body),"sha256":hashlib.sha256(body).hexdigest(),"repository_path":str(dest).replace("\\","/")})
                page_bytes+=len(body); total+=len(body)
        except Exception as e: errs.append("trial: "+str(e)[:220])
        folder.mkdir(parents=True,exist_ok=True)
        report={"catalogue_id":int(gid),"title":g.get("title"),"trial_url":trial,"final_url":public_final_url(final_url),"http_status":status,"page_title":title,"browser_canvas_verified":False,"captured_count":len(saved),"captured_bytes":page_bytes,"captured":saved,"errors":errs,"complete_package_verified":False,"notes":"Anonymous HTTP GET only; public HTML and directly referenced static assets. No browser canvas, gameplay, login, private API, or access-control bypass was attempted."}
        (folder/"CAPTURE-REPORT.json").write_text(json.dumps(report,indent=2,ensure_ascii=False)+"\n",encoding="utf-8")
        results.append({"id":int(gid),"title":g.get("title"),"status":status,"files":len(saved),"bytes":page_bytes,"result":"public_shell_assets_captured" if saved else "no_public_static_assets_captured"})
        print(json.dumps(results[-1],ensure_ascii=False),flush=True)
    summary={"catalogue_total":len(data.get("games",[])),"candidates_in_shard":len(games),"shard":shard,"shards":n,"new_game_routes_found":sum(1 for x in results if x["files"]>0),"total_bytes":total,"results":results,"complete_packages_verified":0,"gameplay_verified":0}
    (OUT/f"DISCOVERY-SHARD-{shard}.json").write_text(json.dumps(summary,indent=2,ensure_ascii=False)+"\n",encoding="utf-8")
    print(json.dumps({k:v for k,v in summary.items() if k!="results"},ensure_ascii=False))
if __name__=="__main__": main()
