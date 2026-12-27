#!/usr/bin/env python3
"""Anonymous public static-asset capture for one JILI trial route; no browser or credentials."""
from __future__ import annotations
import hashlib, html.parser, json, os, re
from pathlib import Path
from urllib.parse import urljoin, urlsplit, parse_qsl
from urllib.request import Request, urlopen
from urllib.error import URLError, HTTPError

TRACKER=Path("data/jili-recovery-status.json")
OUT=Path("recovery/trial-captures")
MAX_FILE=10*1024*1024
MAX_GAME=15*1024*1024
MAX_TOTAL=60*1024*1024
MAX_ASSETS=80
TIMEOUT=15
STATIC_EXTS={".js",".mjs",".json",".css",".wasm",".bin",".plist",".png",".jpg",".jpeg",".webp",".gif",".svg",".mp3",".ogg",".wav",".mp4",".webm",".ttf",".otf",".woff",".woff2",".fnt",".cconb",".zip",".atlas",".skel"}
SENSITIVE={"token","access_token","authorization","auth","signature","sig","session","sessionid","sid","jwt","key"}
ASSET_RE=re.compile(r"""url\(\s*['"]?([^'")]+)['"]?\s*\)|@import\s+['"]([^'"]+)['"]""",re.I)

class RefParser(html.parser.HTMLParser):
    def __init__(self):
        super().__init__()
        self.refs=[]
        self.title_parts=[]
        self.in_title=False
    def handle_starttag(self,tag,attrs):
        a=dict(attrs)
        if tag.lower()=="title": self.in_title=True
        for key in ("src","poster"):
            if a.get(key): self.refs.append(a[key])
        if tag.lower()=="link" and a.get("href"):
            rel=set((a.get("rel") or "").lower().split())
            if rel.intersection({"stylesheet","preload","modulepreload","icon"}):
                self.refs.append(a["href"])
    def handle_endtag(self,tag):
        if tag.lower()=="title": self.in_title=False
    def handle_data(self,data):
        if self.in_title: self.title_parts.append(data)

def safe_url(url):
    p=urlsplit(url)
    if p.scheme not in ("http","https") or not p.netloc: return False
    if "/api/" in p.path.lower() or "/graphql" in p.path.lower(): return False
    if {k.lower() for k,v in parse_qsl(p.query,keep_blank_values=True)} & SENSITIVE: return False
    return True

def get(url,limit):
    req=Request(url,headers={"User-Agent":"Mozilla/5.0 (compatible; JILI-Public-Asset-Research/1.0)","Accept":"*/*"})
    with urlopen(req,timeout=TIMEOUT) as r:
        if r.status!=200: return None,None,None
        body=r.read(limit+1)
        if len(body)>limit: return None,None,None
        return body,r.headers.get("Content-Type","").split(";",1)[0].strip().lower(),r.geturl()

def main():
    data=json.loads(TRACKER.read_text(encoding="utf-8"))
    games=[g for g in data.get("games",[]) if g.get("trialRoute")]
    shard_count=max(1,int(os.getenv("JILI_SHARD_COUNT","251")))
    shard_index=int(os.getenv("JILI_SHARD_INDEX","0"))
    selected=[g for i,g in enumerate(games) if i % shard_count == shard_index]
    OUT.mkdir(parents=True,exist_ok=True)
    total=0; results=[]
    for g in selected:
        gid=str(g["catalogueId"]); page_url=g["trialRoute"]; folder=OUT/gid
        folder.mkdir(parents=True,exist_ok=True)
        captured=[]; errors=[]; seen=set(); game_bytes=0; title=""
        try:
            page_body,_,final_url=get(page_url,2*1024*1024)
            if not page_body: raise RuntimeError("trial page returned no readable HTTP 200 body")
            parser=RefParser(); parser.feed(page_body.decode("utf-8","replace"))
            title=" ".join(" ".join(parser.title_parts).split())
            pending=[urljoin(final_url,x.strip()) for x in parser.refs if x.strip()]
            while pending and len(captured)<MAX_ASSETS:
                asset_url=pending.pop(0)
                if not safe_url(asset_url): continue
                parts=urlsplit(asset_url)
                qkeys={k.lower() for k,v in parse_qsl(parts.query,keep_blank_values=True)}
                if qkeys & SENSITIVE: continue
                host=re.sub(r"[^a-zA-Z0-9.-]","_",parts.netloc.lower())
                rel=re.sub(r"[^a-zA-Z0-9._/-]","_",parts.path.lstrip("/") or "index")
                ext=Path(rel).suffix.lower()
                if ext not in STATIC_EXTS: continue
                if parts.query: rel+=".__q_"+hashlib.sha256(parts.query.encode()).hexdigest()[:8]
                key=host+"/"+rel
                if key in seen: continue
                try:
                    body,mime,actual_url=get(asset_url,MAX_FILE)
                    if not body: continue
                    actual=urlsplit(actual_url)
                    if not safe_url(actual_url): continue
                    if not (Path(actual.path).suffix.lower() in STATIC_EXTS or mime.startswith(("application/javascript","text/javascript","application/json","application/wasm","application/octet-stream","text/css","image/","audio/","font/"))): continue
                    if game_bytes+len(body)>MAX_GAME or total+len(body)>MAX_TOTAL: continue
                    dest=folder/host/rel
                    dest.parent.mkdir(parents=True,exist_ok=True)
                    dest.write_bytes(body)
                    seen.add(key); game_bytes+=len(body); total+=len(body)
                    captured.append({"host":host,"url_path":actual.path,"content_type":mime,"bytes":len(body),"sha256":hashlib.sha256(body).hexdigest(),"repository_path":str(dest).replace("\\","/")})
                    if mime=="text/css" or ext==".css":
                        css=body.decode("utf-8","replace")
                        for match in ASSET_RE.finditer(css):
                            ref=match.group(1) or match.group(2)
                            if ref and not ref.startswith(("data:","blob:")):
                                pending.append(urljoin(actual_url,ref.strip()))
                except (HTTPError,URLError,TimeoutError,ValueError) as e:
                    errors.append("asset: "+str(e)[:180])
        except (HTTPError,URLError,TimeoutError,ValueError,RuntimeError) as e:
            errors.append("page: "+str(e)[:250])
        report={"catalogue_id":int(gid),"catalogue_title":g.get("title"),"trial_url":page_url,"page_title":title,"capture_method":"anonymous_public_http_html_css_static_references","captured_count":len(captured),"captured_bytes":game_bytes,"captured":captured,"errors":errors,"complete_package_verified":False,"notes":"Only publicly referenced static assets from an anonymous page response and linked CSS are saved. No browser execution, login, gameplay action, private API, or access-control bypass was used; dynamic and unreferenced resources may be absent."}
        (folder/"CAPTURE-REPORT.json").write_text(json.dumps(report,indent=2,ensure_ascii=False)+"\n",encoding="utf-8")
        results.append({"id":int(gid),"title":g.get("title"),"files":len(captured),"bytes":game_bytes,"errors":len(errors)})
        print(json.dumps({"shard":shard_index,"game":gid,"files":len(captured),"bytes":game_bytes,"errors":len(errors)}),flush=True)
    summary={"shard_index":shard_index,"shard_count":shard_count,"trial_route_total":len(selected),"games_captured":len(results),"total_bytes":total,"results":results,"limitations":["Trial routes only; catalogue-only entries require separate public-launch discovery.","Only HTML-referenced assets and CSS-linked assets are collected; runtime-loaded resources may be absent.","Capture is not proof of package completeness or playability."]}
    (OUT/f"BATCH-CAPTURE-REPORT-{shard_index}.json").write_text(json.dumps(summary,indent=2,ensure_ascii=False)+"\n",encoding="utf-8")
    print(json.dumps({"summary":summary},ensure_ascii=False))
if __name__=="__main__": main()
