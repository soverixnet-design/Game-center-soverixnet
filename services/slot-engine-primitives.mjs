// POKIE-inspired, independently implemented slot primitives.
// Kept dependency-free so the isolated ID49 practice engine can run in Node.js
// without importing another project's runtime or RNG defaults.

export function drawWeightedSymbol(symbols, weights, randomInt) {
  if (!Array.isArray(symbols) || symbols.length === 0) throw new TypeError('symbols required');
  if (typeof randomInt !== 'function') throw new TypeError('randomInt required');
  const total = symbols.reduce((sum, symbol) => {
    const weight = weights?.[symbol];
    if (!Number.isSafeInteger(weight) || weight <= 0) throw new TypeError('positive integer weights required');
    return sum + weight;
  }, 0);
  const ticket = randomInt(total);
  if (!Number.isSafeInteger(ticket) || ticket < 0 || ticket >= total) throw new RangeError('randomInt(max) must return an integer in [0,max)');
  let cursor = ticket;
  for (const symbol of symbols) {
    cursor -= weights[symbol];
    if (cursor < 0) return symbol;
  }
  throw new Error('weighted draw failed');
}

export function evaluateLeftToRightWays(grid, rules) {
  const { payingSymbols, wildSymbol, littleJokerSymbol, bigJokerSymbol, goldenSymbols } = rules;
  const wins = [];
  const reels = grid.length;
  for (const symbol of payingSymbols) {
    let ways = 1;
    let matchedReels = 0;
    const positions = [];
    const goldenPositions = [];
    for (let reel = 0; reel < reels; reel++) {
      const rows = [];
      for (let row = 0; row < grid[reel].length; row++) {
        const cell = grid[reel][row];
        if ((goldenSymbols?.[cell] ?? cell) === symbol ||
            cell === wildSymbol ||
            (littleJokerSymbol && cell === littleJokerSymbol) ||
            (bigJokerSymbol && cell === bigJokerSymbol)) {
          rows.push(row);
          if (goldenSymbols?.[cell] === symbol) goldenPositions.push([reel, row]);
        }
      }
      if (rows.length === 0) break;
      matchedReels++;
      ways *= rows.length;
      for (const row of rows) positions.push([reel, row]);
    }
    if (matchedReels >= 3) wins.push({ symbol, matchedReels, ways, positions, goldenPositions });
  }
  return wins;
}

/**
 * Deterministic win/remove/refill loop. The caller owns evaluation, removal,
 * refill, feature transforms and event shape; this primitive owns sequencing
 * and the hard maximum-step guard.
 */
export function resolveCascades({ initialGrid, maxSteps, evaluate, applyCascade }) {
  if (!Array.isArray(initialGrid) || !Number.isSafeInteger(maxSteps) || maxSteps < 1) throw new TypeError('valid grid and maxSteps required');
  if (typeof evaluate !== 'function' || typeof applyCascade !== 'function') throw new TypeError('evaluate and applyCascade callbacks required');
  const grid = initialGrid.map(reel => [...reel]);
  const cascades = [];
  for (let step = 0; step < maxSteps; step++) {
    const wins = evaluate(grid, step);
    if (!Array.isArray(wins)) throw new TypeError('evaluate must return an array');
    if (wins.length === 0) return { finalGrid: grid, cascades, maxStepsReached: false };
    cascades.push(applyCascade(grid, wins, step));
  }
  return { finalGrid: grid, cascades, maxStepsReached: true };
}
