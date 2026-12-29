// Bounded round orchestration only. Symbol generation, ways evaluation and
// scatter/free-game mechanics are delegated to @fromstan/pokie-core.
export function resolveCascades({ initialGrid, maxSteps, evaluate, applyCascade }) {
  if (!Array.isArray(initialGrid) || !Number.isSafeInteger(maxSteps) || maxSteps < 1) {
    throw new TypeError('valid grid and maxSteps required');
  }
  if (typeof evaluate !== 'function' || typeof applyCascade !== 'function') {
    throw new TypeError('evaluate and applyCascade callbacks required');
  }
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
