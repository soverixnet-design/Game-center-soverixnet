import test from 'node:test';
import assert from 'node:assert/strict';
import { resolveCascades } from './slot-engine-primitives.mjs';

test('bounded cascade orchestrator sequences POKIE-evaluated wins and stops on a loss', () => {
  const calls = [];
  const result = resolveCascades({
    initialGrid: [['A']],
    maxSteps: 3,
    evaluate: (grid, step) => step < 2 ? [{ step }] : [],
    applyCascade: (grid, wins, step) => {
      calls.push(step);
      grid[0][0] = 'step-' + step;
      return { step, wins };
    },
  });
  assert.deepEqual(calls, [0, 1]);
  assert.deepEqual(result.cascades.map(item => item.step), [0, 1]);
  assert.deepEqual(result.finalGrid, [['step-1']]);
  assert.equal(result.maxStepsReached, false);
});

test('cascade orchestrator enforces its configured maximum-step guard', () => {
  const result = resolveCascades({
    initialGrid: [['A']],
    maxSteps: 1,
    evaluate: () => [{}],
    applyCascade: () => ({ ok: true }),
  });
  assert.equal(result.maxStepsReached, true);
});
