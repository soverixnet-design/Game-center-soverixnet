import test from 'node:test';
import assert from 'node:assert/strict';
import { runSuperAcePracticeRound } from './super-ace-id49-engine.mjs';
const config={symbols:['A','K','W','S'],weights:{A:1,K:1,W:1,S:1},payingSymbols:['A','K'],wildSymbol:'W',scatterSymbol:'S',freeSpinsAward:10};
function seq(values){let i=0;return max=>values[i++%values.length]%max;}
test('returns isolated 5x4 mechanics without wallet settlement',()=>{
 const r=runSuperAcePracticeRound({config,randomInt:seq(Array(20).fill(0))});
 assert.deepEqual(r.gridSize,{reels:5,rows:4}); assert.equal(r.gameId,49);
 assert.equal(r.wallet,'NOT_TOUCHED'); assert.equal(r.settlement,'NOT_CALCULATED_PAYTABLE_REQUIRED');
});
test('awards configured free spins when at least three scatters land',()=>{
 const r=runSuperAcePracticeRound({config,randomInt:seq(Array(20).fill(3))});
 assert.equal(r.initialScatterCount,20); assert.equal(r.freeSpinsAwarded,10);
});
test('counts ways across the first three consecutive reels and stops at a gap',()=>{
 // First 3 reels are all A (4 x 4 x 4 ways); reels 4-5 are K.
 // The cascade refill is also K, so it cannot create another A win.
 const values=[...Array(12).fill(0),...Array(8).fill(1),...Array(100).fill(1)];
 const r=runSuperAcePracticeRound({config,randomInt:seq(values)});
 const firstA=r.cascades[0].wins.find(w=>w.symbol==='A');
 assert.equal(firstA.matchedReels,3);
 assert.equal(firstA.ways,64);
 assert.equal(r.cascades.some(c=>c.wins.some(w=>w.symbol==='A')),true);
 assert.equal(r.wallet,'NOT_TOUCHED');
});
test('rejects an invalid random source',()=>{
 assert.throws(()=>runSuperAcePracticeRound({config,randomInt:()=>-1}),/randomInt/);
});

test('uses explicitly configured base-game cascade multiplier ladder',()=>{
 const cfg={...config,multiplierLadders:{base:[1,2,3,5]}};
 const values=[...Array(12).fill(0),...Array(8).fill(1),...Array(100).fill(1)];
 const r=runSuperAcePracticeRound({config:cfg,randomInt:seq(values)});
 assert.equal(r.cascades[0].multiplier,1);
 assert.equal(r.gameMode,'base');
});
test('uses explicitly configured free-game multiplier ladder without calculating payout',()=>{
 const cfg={...config,multiplierLadders:{free:[2,4,6,10]}};
 const values=[...Array(12).fill(0),...Array(8).fill(1),...Array(100).fill(1)];
 const r=runSuperAcePracticeRound({config:cfg,randomInt:seq(values),gameMode:'free'});
 assert.equal(r.cascades[0].multiplier,2);
 assert.equal(r.settlement,'NOT_CALCULATED_PAYTABLE_REQUIRED');
 assert.equal(r.wallet,'NOT_TOUCHED');
});
test('rejects invalid multiplier ladders',()=>{
 const cfg={...config,multiplierLadders:{base:[1,0,3]}};
 assert.throws(()=>runSuperAcePracticeRound({config:cfg,randomInt:seq(Array(20).fill(0))}),/multiplierLadders/);
});
