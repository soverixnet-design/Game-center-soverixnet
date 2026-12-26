#!/usr/bin/env python3
"""Discover additional anonymous JILI trial routes and preserve public static assets.\nThis scanner is intentionally non-interactive and never starts a round."""
from __future__ import annotations
import hashlib, json, os, re
from pathlib import Path
from urllib.parse import urlsplit
from playwright.sync_api import sync_playwright

TRACKER=Path("data/jili-recovery-status.json")
OUT=Path("recovery/discovered-trials")
WAIT_MS=4500
MAX_FILE=10*1024*1024
MAX_GAME=15*1024*1024
MAX_TOTAL=60*1024*1024
EXTS={".js",".mjs",".json",".css",".wasm",".bin",".plist",".png",".jpg",".jpeg",".webp",".gif",".svg",".mp3",".ogg",".wav",".mp4",".webm",".ttf",".otf",".woff",".woff2",".fnt",".cconb",".zip",".atlas",".skel"}
SENSITIVE={"token","access_token","authorization","auth","signature","sig","session","sessionid","sid","jwt","key"}

def main():
    data=json.loads(TRACKER.read_text(encoding="utf-8"))
    games=[g for g in data.get("games",[]) if not g.get("trialRoute")]
    n=max(1,int(os.getenv("JILI_DISCOVERY_SHARDS","7")))
    shard=int(os.getenv("JILI_DISCOVERY_SHARD","0"))
    games=[g for i,g in enumerate(games) if i%n==shard]
    OUT.mkdir(parents=True,exist_ok=True)
    total=0; results=[]
    with sync_playwright() as p:
        browser=p.chromium.launch(headless=True)
        for g in games:
            gid=str(g["catalogueId"]); url=f"https://jiligames.com/PlusTrial/{gid}/en-US"
            buffered=[]; seen=set(); errs=[]; page_bytes=0; title=""; status=None
            def on_response(resp):
                nonlocal page_bytes
                try:
                    if resp.status!=200: return
                    u=urlsplit(resp.url)
                    if u.scheme not in ("http","https") or "/api/" in u.path.lower() or "/graphql" in u.path.lower(): return
                    if {k.lower() for k in re.findall(r"(?:^|&)([^=&]+)=",u.query)} & SENSITIVE: return
                    mime=resp.headers.get("content-type","").split(";",1)[0].strip().lower()
                    ext=Path(u.path).suffix.lower()
                    if ext not in EXTS and not mime.startswith(("application/javascript","text/javascript","application/json","application/wasm","application/octet-stream","text/css","image/","audio/","font/")): return
                    body=resp.body()
                    if not body or len(body)>MAX_FILE or page_bytes+len(body)>MAX_GAME: return
                    host=re.sub(r"[^a-zA-Z0-9.-]","_",u.netloc.lower())
                    rel=re.sub(r"[^a-zA-Z0-9._/-]","_",u.path.lstrip("/") or "index")
                    if not Path(rel).suffix: rel+=".asset"
                    if u.query: rel+=".__q_"+hashlib.sha256(u.query.encode()).hexdigest()[:8]
                    key=host+"/"+rel
                    if key in seen: return
                    seen.add(key); page_bytes+=len(body)
                    buffered.append((host,rel,body,mime,u.path))
                except Exception as e: errs.append(str(e)[:180])
            ctx=browser.new_context(viewport={"width":1365,"height":850},locale="en-US")
            page=ctx.new_page(); page.on("response",on_response)
            try:
                resp=page.goto(url,wait_until="domcontentloaded",timeout=15000)
                status=resp.status if resp else None
                page.wait_for_timeout(WAIT_MS)
                title=page.title()
                canvases=page.locator("canvas").count()
            except Exception as e:
                canvases=0; errs.append("navigation: "+str(e)[:220])
            finally: ctx.close()
            saved=[]; game_bytes=0
            # A candidate is retained only when the public page actually instantiates a game canvas.
            if canvases>0 and buffered:
                folder=OUT/gid
                for host,rel,body,mime,path in buffered:
                    if total+len(body)>MAX_TOTAL: break
                    dest=folder/host/rel; dest.parent.mkdir(parents=True,exist_ok=True); dest.write_bytes(body)
                    total+=len(body); game_bytes+=len(body)
                    saved.append({"host":host,"url_path":path,"content_type":mime,"bytes":len(body),"sha256":hashlib.sha256(body).hexdigest(),"repository_path":str(dest).replace("\\","/")})
                report={"catalogue_id":int(gid),"title":g.get("title"),"trial_url":url,"http_status":status,"page_title":title,"canvas_count":canvases,"captured_count":len(saved),"captured_bytes":game_bytes,"captured":saved,"errors":errs,"complete_package_verified":False,"notes":"New route discovered by anonymous public navigation; only static responses served to a page that instantiated a canvas were retained. No login, gameplay action, private API, or access-control bypass."}
                (folder/"CAPTURE-REPORT.json").write_text(json.dumps(report,indent=2,ensure_ascii=False)+"\n",encoding="utf-8")
                results.append({"id":int(gid),"title":g.get("title"),"status":status,"canvas":canvases,"files":len(saved),"bytes":game_bytes})
            else:
                results.append({"id":int(gid),"title":g.get("title"),"status":status,"canvas":canvases,"files":0,"bytes":0,"result":"no_game_canvas_observed"})
            print(json.dumps(results[-1],ensure_ascii=False),flush=True)
        browser.close()
    report={"catalogue_total":len(data.get("games",[])),"candidates_in_shard":len(games),"shard":shard,"shards":n,"new_game_routes_found":sum(1 for x in results if x["files"]>0),"total_bytes":total,"results":results,"complete_packages_verified":0}
    (OUT/f"DISCOVERY-SHARD-{shard}.json").write_text(json.dumps(report,indent=2,ensure_ascii=False)+"\n",encoding="utf-8")
    print(json.dumps({"summary":{k:v for k,v in report.items() if k!="results"}},ensure_ascii=False))
if __name__=="__main__": main()
