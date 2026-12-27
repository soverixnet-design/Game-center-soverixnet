const http = require("node:http");
const fs = require("node:fs");
const path = require("node:path");
const { randomInt, randomUUID } = require("node:crypto");
const PORT = Number(process.env.PORT || 8787);
const START_BALANCE = 10000;
const MULTIPLIERS = [12,5,2,1.2,0.6,0.3,0.6,1.2,2,5,12];
const DATA_DIR = process.env.DATA_DIR || path.join(__dirname,"data");
const DATA_FILE = path.join(DATA_DIR,"state.json");
const balances = new Map(), rounds = new Map();
let stateQueue = Promise.resolve(), writeQueue = Promise.resolve();

// Serialize every balance mutation and state snapshot; no two requests can spend the same balance.
function withStateLock(fn) {
  const result = stateQueue.then(fn);
  stateQueue = result.catch(() => {});
  return result;
}
function loadState() {
  balances.clear(); rounds.clear();
  try {
    const s = JSON.parse(fs.readFileSync(DATA_FILE,"utf8"));
    for (const [p,b] of Object.entries(s.balances || {})) if (Number.isSafeInteger(b) && b >= 0) balances.set(p,b);
    for (const r of (s.rounds || []).slice(-500)) if (r && typeof r.id === "string") rounds.set(r.id,r);
  } catch (e) { if (e.code !== "ENOENT") throw new Error("Could not load demo state: "+e.message); }
}
function persistState() {
  const snapshot = JSON.stringify({version:1,balances:Object.fromEntries(balances),rounds:[...rounds.values()].slice(-500)});
  writeQueue = writeQueue.then(async () => {
    await fs.promises.mkdir(DATA_DIR,{recursive:true});
    const tmp = DATA_FILE+"."+randomUUID()+".tmp";
    try {
      await fs.promises.writeFile(tmp,snapshot,{mode:0o600,flag:"wx"});
      await fs.promises.rename(tmp,DATA_FILE);
    } catch(e) { await fs.promises.rm(tmp,{force:true}).catch(()=>{}); throw e; }
  });
  return writeQueue;
}
function resolveOutcome() { const slot=randomInt(0,MULTIPLIERS.length); return {slot,multiplier:MULTIPLIERS[slot]}; }
function json(res,status,body) {
  res.writeHead(status,{"content-type":"application/json; charset=utf-8","cache-control":"no-store","access-control-allow-origin":"*"});
  res.end(JSON.stringify(body));
}
function readBody(req) {
  return new Promise((resolve,reject)=>{
    let data="";
    req.on("data",c=>{data+=c;if(data.length>8192){reject(new Error("payload too large"));req.destroy();}});
    req.on("end",()=>{try{resolve(JSON.parse(data||"{}"));}catch{reject(new Error("invalid JSON"));}});
    req.on("error",reject);
  });
}
loadState();
const server=http.createServer(async(req,res)=>{
  if(req.method==="OPTIONS"){res.writeHead(204,{"access-control-allow-origin":"*","access-control-allow-methods":"GET,POST,OPTIONS","access-control-allow-headers":"content-type"});return res.end();}
  const url=new URL(req.url,"http://localhost");
  if(req.method==="GET"&&url.pathname==="/api/state"){
    const player=(url.searchParams.get("player")||"demo").slice(0,40);
    try {
      const state=await withStateLock(async()=>{
        if(!balances.has(player)){balances.set(player,START_BALANCE);await persistState();}
        return {player,balance:balances.get(player),multipliers:MULTIPLIERS,recent:[...rounds.values()].filter(r=>r.player===player).slice(-10).reverse()};
      });
      return json(res,200,state);
    } catch(e){return json(res,500,{error:e.message||"Could not load demo state."});}
  }
  if(req.method==="POST"&&url.pathname==="/api/play"){
    let body;try{body=await readBody(req);}catch(e){return json(res,400,{error:e.message||"Invalid request."});}
    const player=String(body.player||"demo").trim().slice(0,40),bet=Number(body.bet);
    if(!player)return json(res,400,{error:"Player is required."});
    if(!Number.isSafeInteger(bet)||bet<1||bet>1000)return json(res,400,{error:"Bet must be a whole number from 1 to 1000."});
    try {
      const result=await withStateLock(async()=>{
        if(!balances.has(player))balances.set(player,START_BALANCE);
        const balance=balances.get(player);
        if(bet>balance)return {status:409,body:{error:"Insufficient demo coins.",balance}};
        const {slot,multiplier}=resolveOutcome(),payout=Math.floor(bet*multiplier),nextBalance=balance-bet+payout;
        const round={id:randomUUID(),player,bet,slot,multiplier,payout,net:payout-bet,balance:nextBalance,at:new Date().toISOString()};
        balances.set(player,nextBalance);rounds.set(round.id,round);
        while(rounds.size>500)rounds.delete(rounds.keys().next().value);
        await persistState();
        return {status:200,body:round};
      });
      return json(res,result.status,result.body);
    }catch(e){return json(res,500,{error:e.message||"Could not save demo round."});}
  }
  if(req.method==="GET"&&url.pathname==="/"){res.writeHead(200,{"content-type":"text/html; charset=utf-8"});return fs.createReadStream(path.join(__dirname,"public","index.html")).pipe(res);}
  res.writeHead(404,{"content-type":"text/plain"});res.end("Not found");
});
if(require.main===module)server.listen(PORT,()=>console.log("Plinko Football running on :"+PORT));
module.exports={MULTIPLIERS,resolveOutcome,server,loadState,persistState,withStateLock,balances,rounds};
