#!/usr/bin/env python3
"""Anonymous public static-asset collection for every JILI catalogue trial route.
No login, private API calls, gameplay actions, or access-control bypasses.
"""
from __future__ import annotations
import hashlib, json, re, time
from pathlib import Path
from urllib.parse import urlsplit
from playwright.sync_api import sync_playwright

TRACKER = Path("data/jili-recovery-status.json")
OUT = Path("recovery/trial-captures")
MAX_FILE = 10 * 1024 * 1024
MAX_GAME = 15 * 1024 * 1024
MAX_TOTAL = 300 * 1024 * 1024
PAGE_WAIT_MS = 12000
STATIC_EXTS = {".js",".mjs",".json",".css",".wasm",".bin",".plist",".png",".jpg",".jpeg",".webp",".gif",".svg",".mp3",".ogg",".wav",".mp4",".webm",".ttf",".otf",".woff",".woff2",".fnt",".cconb",".zip",".atlas",".skel"}
SENSITIVE = {"token","access_token","authorization","auth","signature","sig","session","sessionid","sid","jwt","key"}

def main():
    data=json.loads(TRACKER.read_text(encoding="utf-8"))
    games=[g for g in data.get("games",[]) if g.get("trialRoute")]
    OUT.mkdir(parents=True,exist_ok=True)
    total=0
    results=[]
    with sync_playwright() as p:
        browser=p.chromium.launch(headless=True)
        for g in games:
            gid=str(g["catalogueId"])
            url=g["trialRoute"]
            folder=OUT/gid
            folder.mkdir(parents=True,exist_ok=True)
            captured=[]
            errors=[]
            seen=set()
            game_bytes=0
            title=""
            def on_response(response):
                nonlocal total,game_bytes
                try:
                    if response.status != 200: return
                    parts=urlsplit(response.url)
                    if parts.scheme not in ("http","https"): return
                    if "/api/" in parts.path.lower() or "/graphql" in parts.path.lower(): return
                    qkeys={k.lower() for k in re.findall(r"(?:^|&)([^=&]+)=",parts.query)}
                    if qkeys & SENSITIVE: return
                    mime=response.headers.get("content-type","").split(";",1)[0].strip().lower()
                    ext=Path(parts.path).suffix.lower()
                    if ext not in STATIC_EXTS and not mime.startswith(("application/javascript","text/javascript","application/json","application/wasm","application/octet-stream","text/css","image/","audio/","font/")): return
                    body=response.body()
                    if not body or len(body)>MAX_FILE: return
                    host=re.sub(r"[^a-zA-Z0-9.-]","_",parts.netloc.lower())
                    rel=re.sub(r"[^a-zA-Z0-9._/-]","_",parts.path.lstrip("/") or "index")
                    if not Path(rel).suffix: rel += ".asset"
                    if parts.query: rel += ".__q_"+hashlib.sha256(parts.query.encode()).hexdigest()[:8]
                    key=host+"/"+rel
                    if key in seen: return
                    if game_bytes+len(body)>MAX_GAME or total+len(body)>MAX_TOTAL: return
                    dest=folder/host/rel
                    dest.parent.mkdir(parents=True,exist_ok=True)
                    dest.write_bytes(body)
                    seen.add(key); game_bytes+=len(body); total+=len(body)
                    captured.append({"host":host,"url_path":parts.path,"content_type":mime,"bytes":len(body),"sha256":hashlib.sha256(body).hexdigest(),"repository_path":str(dest).replace("\\","/")})
                except Exception as e:
                    errors.append(str(e)[:200])
            context=browser.new_context(viewport={"width":1365,"height":850},locale="en-US")
            page=context.new_page()
            page.on("response",on_response)
            try:
                page.goto(url,wait_until="domcontentloaded",timeout=35000)
                page.wait_for_timeout(PAGE_WAIT_MS)
                title=page.title()
            except Exception as e:
                errors.append("navigation: "+str(e)[:300])
            finally:
                context.close()
            report={"catalogue_id":int(gid),"catalogue_title":g.get("title"),"trial_url":url,"page_title":title,"capture_method":"anonymous_public_browser_static_responses","captured_count":len(captured),"captured_bytes":game_bytes,"captured":captured,"errors":errors,"complete_package_verified":False,"notes":"Only publicly served static responses observed during one page visit are saved; lazy/gameplay-only resources may remain. No login, gameplay action, private API, or access-control bypass was used."}
            (folder/"CAPTURE-REPORT.json").write_text(json.dumps(report,indent=2,ensure_ascii=False)+"\n",encoding="utf-8")
            results.append({"id":int(gid),"title":g.get("title"),"files":len(captured),"bytes":game_bytes,"errors":len(errors)})
            print(json.dumps({"game":gid,"files":len(captured),"bytes":game_bytes,"errors":len(errors)}),flush=True)
            if total>=MAX_TOTAL: break
        browser.close()
    summary={"catalogue_total":len(data.get("games",[])),"trial_route_total":len(games),"games_captured":len(results),"total_bytes":total,"results":results,"limitations":["Trial routes only; catalogue-only entries require separate public-launch discovery.","One anonymous visit per trial route; resources not requested by the page are not captured.","Capture is not proof of package completeness or playability."]}
    (OUT/"BATCH-CAPTURE-REPORT.json").write_text(json.dumps(summary,indent=2,ensure_ascii=False)+"\n",encoding="utf-8")
    print(json.dumps({"summary":summary},ensure_ascii=False))
if __name__=="__main__": main()
