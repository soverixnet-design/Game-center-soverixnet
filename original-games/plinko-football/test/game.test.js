const test = require("node:test");
const assert = require("node:assert/strict");
const fs = require("node:fs");
const os = require("node:os");
const path = require("node:path");

const dataDir = fs.mkdtempSync(path.join(os.tmpdir(),"plinko-test-"));
process.env.DATA_DIR = dataDir;
const { MULTIPLIERS, resolveOutcome, server, loadState, balances, rounds } = require("../server");
let base;

test("board has eleven symmetric payout slots", () => {
  assert.equal(MULTIPLIERS.length,11);
  assert.deepEqual(MULTIPLIERS,[...MULTIPLIERS].reverse());
});
test("server outcome always maps to a valid slot", () => {
  for(let i=0;i<2000;i++){
    const r=resolveOutcome();
    assert.ok(Number.isInteger(r.slot)&&r.slot>=0&&r.slot<11);
    assert.equal(r.multiplier,MULTIPLIERS[r.slot]);
  }
});
test("HTTP game supports concurrent rounds without losing balance updates", async t => {
  await new Promise(resolve=>server.listen(0,"127.0.0.1",resolve));
  t.after(async()=>{await new Promise(resolve=>server.close(resolve));fs.rmSync(dataDir,{recursive:true,force:true});});
  base="http://127.0.0.1:"+server.address().port;

  const stateResponse=await fetch(base+"/api/state?player=concurrency-test");
  assert.equal(stateResponse.status,200);
  const initial=await stateResponse.json();
  assert.equal(initial.balance,10000);

  const responses=await Promise.all(Array.from({length:30},()=>fetch(base+"/api/play",{
    method:"POST",headers:{"content-type":"application/json"},
    body:JSON.stringify({player:"concurrency-test",bet:10})
  })));
  assert.ok(responses.every(r=>r.status===200));
  const played=await Promise.all(responses.map(r=>r.json()));
  assert.equal(new Set(played.map(r=>r.id)).size,30);
  assert.ok(played.every(r=>r.slot>=0&&r.slot<11&&r.multiplier===MULTIPLIERS[r.slot]));

  const finalResponse=await fetch(base+"/api/state?player=concurrency-test");
  const final=await finalResponse.json();
  const expected=10000+played.reduce((sum,r)=>sum+r.payout-r.bet,0);
  assert.equal(final.balance,expected);
  assert.equal(final.recent.length,10);
  assert.equal(rounds.size,30);

  const beforeInvalid=rounds.size;
  const invalid=await fetch(base+"/api/play",{method:"POST",headers:{"content-type":"application/json"},body:JSON.stringify({player:"concurrency-test",bet:0})});
  assert.equal(invalid.status,400);
  assert.equal(rounds.size,beforeInvalid);

  // Reload the persisted JSON as a process restart would.
  balances.clear();rounds.clear();loadState();
  assert.equal(balances.get("concurrency-test"),expected);
  assert.equal(rounds.size,30);
});
test("invalid bets are rejected without creating a round", async()=>{
  const before=rounds.size;
  const r=await fetch(base+"/api/play",{method:"POST",headers:{"content-type":"application/json"},body:JSON.stringify({player:"concurrency-test",bet:0})});
  assert.equal(r.status,400);
  assert.equal(rounds.size,before);
});
