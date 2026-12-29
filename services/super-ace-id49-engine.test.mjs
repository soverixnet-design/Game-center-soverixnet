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
test('rejects an invalid random source',()=>{
 assert.throws(()=>runSuperAcePracticeRound({config,randomInt:()=>-1}),/randomInt/);
});
