import test from 'node:test';
import assert from 'node:assert/strict';
import { createPokieCoreAdapter } from './pokie-core-adapter.mjs';

const config = {
  symbols: ['A', 'K', 'W', 'S'],
  weights: { A: 2, K: 2, W: 1, S: 1 },
  payingSymbols: ['A', 'K'],
  wildSymbol: 'W',
  scatterSymbol: 'S',
  freeSpinsAward: 10,
};
const rng = max => 0;

test('POKIE Core generates a five-reel by four-row screen using injected randomness', () => {
  const adapter = createPokieCoreAdapter({ config, randomInt: rng });
  const grid = adapter.generateGrid();
  assert.equal(grid.length, 5);
  assert.ok(grid.every(reel => reel.length === 4));
});

test('POKIE Core ways analyzer counts left-to-right ways and includes wild substitutions', () => {
  const adapter = createPokieCoreAdapter({ config, randomInt: rng });
  const grid = [
    ['A', 'A', 'W', 'S'],
    ['A', 'W', 'A', 'S'],
    ['W', 'A', 'A', 'S'],
    ['K', 'K', 'K', 'S'],
    ['A', 'A', 'A', 'S'],
  ];
  const wins = adapter.evaluateWays(grid);
  const a = wins.find(win => win.symbol === 'A');
  assert.ok(a);
  assert.equal(a.matchedReels, 3);
  assert.equal(a.ways, 27);
  assert.equal(adapter.countScatters(grid), 5);
  assert.equal(adapter.freeGamesForScatterCount(5), 10);
});

test('POKIE Core normalizes configured Golden symbols only for their mapped paying symbol', () => {
  const goldenConfig = {
    ...config,
    symbols: [...config.symbols, 'GA'],
    weights: { ...config.weights, GA: 1 },
    goldenSymbols: { GA: 'A' },
  };
  const adapter = createPokieCoreAdapter({ config: goldenConfig, randomInt: rng });
  const grid = [
    ['GA', 'GA', 'A', 'S'],
    ['GA', 'W', 'A', 'S'],
    ['W', 'A', 'A', 'S'],
    ['K', 'K', 'K', 'S'],
    ['K', 'K', 'K', 'S'],
  ];
  const win = adapter.evaluateWays(grid).find(item => item.symbol === 'A');
  assert.ok(win);
  assert.equal(win.goldenPositions.length, 3);
});

test('rejects invalid injected randomness and oversized reel strips', () => {
  assert.throws(() => createPokieCoreAdapter({ config, randomInt: () => -1 }), /randomInt/);
  const huge = { ...config, weights: { A: 10000, K: 1, W: 1, S: 1 } };
  assert.throws(() => createPokieCoreAdapter({ config: huge, randomInt: rng }), /total symbol weight/);
});

test('POKIE Core CascadingSpinResolver resolves ways wins and performs the terminal refill evaluation', () => {
  const adapter = createPokieCoreAdapter({ config, randomInt: max => max - 1 });
  const initialGrid = [
    ['A', 'A', 'A', 'A'],
    ['A', 'A', 'A', 'A'],
    ['A', 'A', 'A', 'A'],
    ['K', 'K', 'K', 'K'],
    ['K', 'K', 'K', 'K'],
  ];
  const result = adapter.resolveCascades({ initialGrid, maxSteps: 1 });
  assert.equal(result.cascades.length, 1);
  assert.equal(result.cascades[0].wins.find(win => win.symbol === 'A').ways, 64);
  assert.equal(result.cascades[0].removedPositions.length, 12);
  assert.deepEqual(result.finalGrid.slice(0, 3).flat(), Array(12).fill('S'));
});

test('POKIE Core cascade resolver rejects an invalid cascade bound', () => {
  const adapter = createPokieCoreAdapter({ config, randomInt: max => max - 1 });
  assert.throws(() => adapter.resolveCascades({
    initialGrid: Array.from({ length: 5 }, () => Array(4).fill('K')),
    maxSteps: 0,
  }), /maxSteps/);
});
