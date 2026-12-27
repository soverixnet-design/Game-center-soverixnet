import http from "node:http";
import { readFile as readStatic } from "node:fs/promises";
import { randomBytes, randomInt } from "node:crypto";
import { readFile, writeFile, rename, mkdir } from "node:fs/promises";
import { existsSync } from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";
import { playRound } from "./engine.mjs";

const ROOT=path.dirname(fileURLToPath(import.meta.url));
const DATA=path.join(ROOT,"data","demo-state.json");
const PORT=Number(process.env.PORT||4177);
let state={balance:10000,rows:3,freeSpins:0,history:[]};
let queue=Promise.resolve();
async function load(){try{if(existsSync(DATA))state=JSON.parse(await readFile(DATA,"utf8"));}catch{state={balance:10000,rows:3,freeSpins:0,history:[]};}}
async function save(){await mkdir(path.dirname(DATA),{recursive:true});const tmp=DATA+".tmp";await writeFile(tmp,JSON.stringify(state,null,2));await rename(tmp,DATA);}
function serial(fn){const next=queue.then(fn);queue=next.catch(()=>{});return next;}
function send(res,status,obj,headers={}){res.writeHead(status,{"content-type":"application/json; charset=utf-8","access-control-allow-origin":"*","cache-control":"no-store",...headers});res.end(JSON.stringify(obj));}
async function body(req){let s="";for await(const c of req)s+=c;if(s.length>4096)throw new Error("Request too large");return s?JSON.parse(s):{};}
const server=http.createServer(async(req,res)=>{
  if(req.method==="OPTIONS"){res.writeHead(204,{"access-control-allow-origin":"*","access-control-allow-methods":"GET,POST,OPTIONS","access-control-allow-headers":"content-type"});return res.end();}
  const url=new URL(req.url,"http://localhost");
  if(req.method==="GET"&&url.pathname==="/api/health")return send(res,200,{ok:true,game:"Golden Temple Original Equivalent",mode:"demo"});
  if(req.method==="GET"&&url.pathname==="/api/state")return send(res,200,{balance:state.balance,rows:state.rows,freeSpins:state.freeSpins,history:state.history.slice(0,20)});
  if(req.method==="POST"&&url.pathname==="/api/reset")return serial(async()=>{state={balance:10000,rows:3,freeSpins:0,history:[]};await save();send(res,200,{ok:true,...state});});
  if(req.method==="POST"&&url.pathname==="/api/spin")return serial(async()=>{
    try{
      const input=await body(req),bet=Number(input.bet);
      if(!Number.isFinite(bet)||bet<1||bet>1000||Math.round(bet*100)!==bet*100)return send(res,400,{error:"Bet must be 1–1000 demo credits (max 2 decimals)."});
      const free=state.freeSpins>0;
      if(!free&&bet>state.balance)return send(res,409,{error:"Insufficient demo credits."});
      if(!free)state.balance=Math.round((state.balance-bet)*100)/100;
      const round=playRound({bet,rows:state.rows,freeSpins:free?state.freeSpins:0,rng:()=>randomInt(0,0x100000000)/0x100000000});
      state.rows=round.rows;
      if(free)state.freeSpins=Math.max(0,state.freeSpins-1);
      if(round.freeSpinsAwarded)state.freeSpins+=round.freeSpinsAwarded;
      state.balance=Math.round((state.balance+round.totalWin)*100)/100;
      const record={id:randomBytes(8).toString("hex"),at:new Date().toISOString(),bet:free?0:bet,...round,freeSpin:free,balanceAfter:state.balance};
      state.history.unshift(record);state.history=state.history.slice(0,100);await save();
      send(res,200,{round:record,balance:state.balance,rows:state.rows,freeSpins:state.freeSpins});
    }catch(e){send(res,400,{error:e.message||"Round failed"});}
  });
  if(req.method==="GET"&&["/","/game","/index.html","/app.js","/style.css"].includes(url.pathname)){
    const name=url.pathname==="/"||url.pathname==="/game"? "index.html":url.pathname.slice(1);
    const types={"index.html":"text/html; charset=utf-8","app.js":"text/javascript; charset=utf-8","style.css":"text/css; charset=utf-8"};
    try{const data=await readStatic(path.join(ROOT,name));res.writeHead(200,{"content-type":types[name],"cache-control":"no-store"});return res.end(data);}
    catch{return send(res,404,{error:"Client file not found"});}
  }
  send(res,404,{error:"Not found"});
});
await load();
server.listen(PORT,"0.0.0.0",()=>console.log(`Golden Temple equivalent API listening on :${PORT}`));
