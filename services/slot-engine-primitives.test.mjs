import test from 'node:test';
import assert from 'node:assert/strict';
import { drawWeightedSymbol, evaluateLeftToRightWays, resolveCascades } from './slot-engine-primitives.mjs';

test('weighted draw respects injected random ticket and never uses ambient Math.random', () => {
  assert.equal(drawWeightedSymbol(['A','B'], {A:2,B:3}, max => max-1), 'B');
  assert.equal(drawWeightedSymbol(['A','B'], {A:2,B:3}, () => 0), 'A');
  assert.throws(() => drawWeightedSymbol(['A'], {A:1}, () => 1), /randomInt/);
});

test('ways evaluator counts all matching rows on consecutive reels from left', () => {
  const grid = [
    ['A','A','W','S'],
    ['A','W','A','S'],
    ['W','A','A','S'],
    ['K','K','K','S'],
    ['A','A','A','S'],
  ];
  const wins = evaluateLeftToRightWays(grid, {payingSymbols:['A'],wildSymbol:'W'});
  assert.equal(wins.length,1);
  assert.equal(wins[0].matchedReels,5);
  assert.equal(wins[0].ways,3*3*3*1*1);
});

test('ways evaluator stops at first reel gap', () => {
  const grid = [['A','A','A','A'],['A','A','A','A'],['K','K','K','K'],['A','A','A','A'],['A','A','A','A']];
  const wins = evaluateLeftToRightWays(grid,{payingSymbols:['A'],wildSymbol:'W'});
  assert.equal(wins[0].matchedReels,2);
});

test('cascade resolver applies deterministic win-remove-refill callbacks with max-step guard', () => {
  const calls=[];
  const result=resolveCascades({
    initialGrid:[['A']],
    maxSteps:3,
    evaluate:(grid,step)=>step<2?[{step}]:[],
    applyCascade:(grid,wins,step)=>{calls.push(step);grid[0][0]='step-'+step;return {step,wins};},
  });
  assert.deepEqual(calls,[0,1]);
  assert.deepEqual(result.cascades.map(x=>x.step),[0,1]);
  assert.deepEqual(result.finalGrid,[['step-1']]);
  assert.equal(result.maxStepsReached,false);
  const capped=resolveCascades({initialGrid:[['A']],maxSteps:1,evaluate:()=>[{}],applyCascade:()=>({ok:true})});
  assert.equal(capped.maxStepsReached,true);
});
