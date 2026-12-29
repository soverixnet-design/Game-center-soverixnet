import test from 'node:test';
import assert from 'node:assert/strict';
import { runSuperAcePracticeRound, runSuperAcePracticeSession, runSuperAcePracticeSimulation, SUPER_ACE_ID49_PUBLIC_RULE_REFERENCE } from './super-ace-id49-engine.mjs';

const config={
  symbols:['A','K','W','S'],
  weights:{A:1,K:1,W:1,S:1},
  payingSymbols:['A','K'],
  wildSymbol:'W',
  scatterSymbol:'S',
  freeSpinsAward:10,
};
function seq(values){let i=0;return max=>values[i++%values.length]%max;}

test('returns isolated 5x4 mechanics without wallet settlement',()=>{
 const r=runSuperAcePracticeRound({config,randomInt:seq(Array(20).fill(0))});
 assert.deepEqual(r.gridSize,{reels:5,rows:4}); assert.equal(r.gameId,49);
 assert.equal(r.wallet,'NOT_TOUCHED'); assert.equal(r.settlement,'NOT_CALCULATED_PAYTABLE_REQUIRED');
});
test('awards configured free spins when at least three scatters land',()=>{
 const r=runSuperAcePracticeRound({config,randomInt:seq(Array(200).fill(3))});
 assert.ok(r.initialScatterCount >= 3); assert.equal(r.freeSpinsAwarded,10);
});
test('counts ways on consecutive reels from the left and stops at the first gap',()=>{
 const initialGrid=Array.from({length:5},(_,reel)=>Array(4).fill(reel<3?'A':'K'));
 const r=runSuperAcePracticeRound({config,randomInt:seq(Array(500).fill(1)),initialGrid,maxCascades:1});
 const firstA=r.cascades[0].wins.find(w=>w.symbol==='A');
 assert.ok(firstA); assert.equal(firstA.matchedReels,3); assert.equal(firstA.ways,64);
 assert.equal(r.cascades[0].wins.some(w=>w.symbol==='K'),false);
 assert.equal(r.wallet,'NOT_TOUCHED');
});

test('awards the documented free-game retrigger amount in free mode',()=>{
 const cfg={...config,freeSpinRetriggerAward:5};
 const r=runSuperAcePracticeRound({config:cfg,randomInt:seq(Array(200).fill(3)),gameMode:'free',initialGrid:Array.from({length:5},()=>Array(4).fill('S'))});
 assert.equal(r.initialScatterCount,20);
 assert.equal(r.freeSpinsAwarded,0);
 assert.equal(r.freeSpinsRetriggered,5);
});

test('rejects an invalid random source',()=>{
 assert.throws(()=>runSuperAcePracticeRound({config,randomInt:()=>-1}),/randomInt/);
});
test('uses explicitly configured base-game cascade multiplier ladder',()=>{
 const cfg={...config,multiplierLadders:{base:[1,2,3,5]}};
 const values=[...Array(12).fill(0),...Array(8).fill(1),...Array(100).fill(1)];
 const r=runSuperAcePracticeRound({config:cfg,randomInt:seq(values)});
 assert.equal(r.cascades[0].multiplier,1); assert.equal(r.gameMode,'base');
});
test('uses explicitly configured free-game multiplier ladder without calculating payout',()=>{
 const cfg={...config,multiplierLadders:{free:[2,4,6,10]}};
 const values=[...Array(12).fill(0),...Array(8).fill(1),...Array(100).fill(1)];
 const r=runSuperAcePracticeRound({config:cfg,randomInt:seq(values),gameMode:'free'});
 assert.equal(r.cascades[0].multiplier,2);
 assert.equal(r.settlement,'NOT_CALCULATED_PAYTABLE_REQUIRED'); assert.equal(r.wallet,'NOT_TOUCHED');
});
test('rejects invalid multiplier ladders',()=>{
 const cfg={...config,multiplierLadders:{base:[1,0,3]}};
 assert.throws(()=>runSuperAcePracticeRound({config:cfg,randomInt:seq(Array(20).fill(0))}),/multiplierLadders/);
});
test('converts a winning Golden Card into a wild at its cleared position',()=>{
 const cfg={
  ...config,
  symbols:['A','K','W','S','GA'],
  weights:{A:1,K:1,W:1,S:1,GA:1},
  goldenSymbols:{GA:'A'},
  goldenSymbolReels:[1,2,3],
 };
 const initialGrid=[Array(4).fill('A'),Array(4).fill('GA'),Array(4).fill('A'),Array(4).fill('K'),Array(4).fill('K')];
 const r=runSuperAcePracticeRound({config:cfg,randomInt:seq(Array(500).fill(1)),initialGrid,maxCascades:1});
 const first=r.cascades[0];
 assert.equal(first.wins.find(w=>w.symbol==='A').ways,64);
 assert.equal(first.goldenConvertedPositions.length,4);
 assert.deepEqual(first.goldenConvertedPositions,[[1,0],[1,1],[1,2],[1,3]]);
 assert.equal(r.wallet,'NOT_TOUCHED');
});
test('Big Joker spreads the configured number of wild copies only onto explicitly eligible reels',()=>{
 const cfg={
  ...config,
  symbols:['A','K','W','S','BJ'],
  weights:{A:1,K:1,W:1,S:1,BJ:1},
  bigJoker:{symbol:'BJ',copyCount:2,eligibleReels:[1,2,3,4]},
 };
 const initial=[
  0,0,0,0,
  4,0,0,0,
  0,0,0,0,
  1,1,1,1,
  1,1,1,1,
 ];
 let i=0;
 const values=[...initial,...Array(100).fill(1)];
 const rng=max=>values[i++]%max;
 const r=runSuperAcePracticeRound({config:cfg,randomInt:rng,maxCascades:1});
 const first=r.cascades[0];
 assert.ok(first.wins.some(w=>w.symbol==='A'));
 assert.equal(first.bigJokerSpreadPositions.length,2);
 assert.deepEqual(first.bigJokerSpreadPositions,[[1,1],[1,2]]);
 assert.equal(new Set(first.bigJokerSpreadPositions.map(([reel,row])=>`${reel}:${row}`)).size,2);
 assert.equal(r.wallet,'NOT_TOUCHED');
});
test('rejects guessed or incomplete Big Joker configuration',()=>{
 const cfg={...config,symbols:[...config.symbols,'BJ'],weights:{...config.weights,BJ:1},bigJoker:{symbol:'BJ',copyCount:2}};
 assert.throws(()=>runSuperAcePracticeRound({config:cfg,randomInt:seq(Array(20).fill(0))}),/eligibleReels/);
});
test('does not convert a Golden Card that is not part of a winning chain',()=>{
 const cfg={
  ...config,
  symbols:['A','K','W','S','GA'],
  weights:{A:1,K:1,W:1,S:1,GA:1},
  goldenSymbols:{GA:'A'},
  goldenSymbolReels:[1,2,3],
 };
 const initialGrid=[['GA','K','K','K'],['S','A','A','A'],['S','K','K','K'],['S','A','A','A'],['S','K','K','K']];
 const r=runSuperAcePracticeRound({config:cfg,randomInt:seq(Array(500).fill(1)),initialGrid,maxCascades:1});
 assert.equal(r.cascades.length,0);
 assert.equal(r.finalGrid.flat().filter(s=>s==='GA').length,4);
});


test('Little Joker substitutes only at its own cell without creating copied wilds',()=>{
 const cfg={
  ...config,
  symbols:['A','K','W','S','LJ'],
  weights:{A:1,K:1,W:1,S:1,LJ:1},
  littleJokerSymbol:'LJ',
 };
 const initialGrid=[Array(4).fill('A'),Array(4).fill('A'),['A','A','A','LJ'],Array(4).fill('K'),Array(4).fill('K')];
 const r=runSuperAcePracticeRound({config:cfg,randomInt:seq(Array(500).fill(1)),initialGrid,maxCascades:1});
 const first=r.cascades[0];
 const aWin=first.wins.find(w=>w.symbol==='A');
 assert.ok(aWin);
 assert.equal(aWin.ways,64);
 assert.ok(aWin.positions.some(([reel,row])=>reel===2 && row===3));
 assert.deepEqual(first.bigJokerSpreadPositions,[]);
 assert.equal(r.wallet,'NOT_TOUCHED');
});


test('runs awarded free games and tracks retriggers in the session state machine',()=>{
 const session=runSuperAcePracticeSession({config,randomInt:max=>max-1,maxFreeSpins:1});
 assert.equal(session.baseSpinsPlayed,1);
 assert.equal(session.freeSpinsAwarded,10);
 assert.equal(session.freeSpinsPlayed,1);
 assert.equal(session.freeSpinsRetriggered,5);
 assert.equal(session.freeSpinsRemaining,14);
 assert.equal(session.freeSpinLimitReached,true);
 assert.equal(session.rounds[0].phase,'base');
 assert.equal(session.rounds[1].phase,'free');
 assert.equal(session.settlement,'NOT_CALCULATED_PAYTABLE_REQUIRED');
 assert.equal(session.wallet,'NOT_TOUCHED');
});
test('runs a session without inventing a paytable or touching a wallet',()=>{
 const session=runSuperAcePracticeSession({config,randomInt:max=>max-1,maxFreeSpins:0});
 assert.equal(session.baseSpinsPlayed,1);
 assert.equal(session.freeSpinsPlayed,0);
 assert.equal(session.freeSpinLimitReached,true);
 assert.equal(session.wallet,'NOT_TOUCHED');
});

test('publishes sourced ID49 mechanics reference without claiming a complete paytable',()=>{
 assert.deepEqual(SUPER_ACE_ID49_PUBLIC_RULE_REFERENCE.multiplierLadders.base,[1,2,3,5]);
 assert.deepEqual(SUPER_ACE_ID49_PUBLIC_RULE_REFERENCE.multiplierLadders.free,[2,4,6,10]);
 assert.deepEqual(SUPER_ACE_ID49_PUBLIC_RULE_REFERENCE.goldenSymbolReels,[1,2,3]);
 assert.equal(SUPER_ACE_ID49_PUBLIC_RULE_REFERENCE.freeSpinsAward,10);
 assert.equal(SUPER_ACE_ID49_PUBLIC_RULE_REFERENCE.freeSpinRetriggerAward,5);
 assert.equal(SUPER_ACE_ID49_PUBLIC_RULE_REFERENCE.bigJoker.maxCopyCount,4);
 assert.equal(SUPER_ACE_ID49_PUBLIC_RULE_REFERENCE.payoutStatus,'REFERENCE_ONLY_INCOMPLETE_PAYTABLE');
});


test('simulation aggregates initial symbols and feature frequencies without payout/RTP claims',()=>{
 const result=runSuperAcePracticeSimulation({config,randomInt:seq(Array(60).fill(0)),rounds:3});
 assert.equal(result.rounds,3);
 assert.equal(Object.values(result.initialSymbolCounts).reduce((a,b)=>a+b,0),60);
 assert.equal(Object.values(result.scatterHistogram).reduce((a,b)=>a+b,0),3);
 assert.equal(result.freeSpinTriggers,3);
 assert.equal(result.payoutMetrics,'OMITTED_NO_VERIFIED_PAYTABLE');
 assert.equal(result.rtp,'NOT_ESTIMATED');
 assert.equal(result.wallet,'NOT_TOUCHED');
});

test('simulation records scatter triggers and enforces its bounded round count',()=>{
 const result=runSuperAcePracticeSimulation({config,randomInt:max=>max-1,rounds:2});
 assert.equal(Object.values(result.scatterHistogram).reduce((a,b)=>a+b,0),2);
 assert.equal(result.freeSpinTriggers,2);
 assert.equal(result.freeSpinTriggerRate,1);
 assert.throws(()=>runSuperAcePracticeSimulation({config,randomInt:()=>0,rounds:100001}),/rounds/);
});


test('round audit records immutable before/after grids and feature decisions per cascade',()=>{
 const cfg={
  ...config,
  symbols:['A','K','W','S','GA'],
  weights:{A:1,K:1,W:1,S:1,GA:1},
  goldenSymbols:{GA:'A'},
  goldenSymbolReels:[1,2,3],
 };
 const values=[...Array(4).fill(0),...Array(4).fill(4),...Array(4).fill(0),...Array(8).fill(1),...Array(100).fill(1)];
 const r=runSuperAcePracticeRound({config:cfg,randomInt:seq(values)});
 assert.equal(r.auditVersion,1);
 assert.equal(r.initialGrid.length,5);
 assert.equal(r.cascades[0].gridBefore.length,5);
 assert.equal(r.cascades[0].gridAfter.length,5);
 assert.equal(r.cascades[0].bigJokerTriggered,false);
 assert.deepEqual(r.cascades[0].gridBefore,r.initialGrid);
 assert.notDeepEqual(r.cascades[0].gridAfter,r.cascades[0].gridBefore);
 assert.deepEqual(r.finalGrid,r.cascades.at(-1).gridAfter);
 assert.equal(r.wallet,'NOT_TOUCHED');
});
