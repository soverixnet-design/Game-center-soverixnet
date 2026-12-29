/**
 * Isolated 5x3 cascade/refill primitive.
 * Adapted from BUMPER CROP's PushFall/ReelAt implementation.
 * Upstream: https://github.com/Z1000k/open-source-slots
 * Original game code: MIT, Copyright (c) 2026 ApexSlots (APEXSLOTS).
 * Game math is ported upstream from slotopol/server, MIT, copyright schwarzlichtbezirk.
 * This file contains no artwork, wallet, network, or casino integration.
 */
export function reelAt(reel, position) {
  if (!Array.isArray(reel) || reel.length === 0) throw new TypeError("reel must be a non-empty array");
  return reel[((position % reel.length) + reel.length) % reel.length];
}

/**
 * Remove winning cells, let symbols above fall down, and refill the top
 * from the symbols immediately above the visible reel window.
 *
 * grid/reels are column-major: grid[reel][row], row 0 is the top.
 * seed[reel] is the strip index currently displayed at the top row.
 * Mutates grid and seed, matching the upstream cascade direction.
 */
export function pushFall(grid, seed, reels, cleared) {
  if (grid.length !== 5 || seed.length !== 5 || reels.length !== 5) {
    throw new RangeError("expected exactly five reels");
  }
  for (let x = 0; x < 5; x++) {
    if (grid[x].length !== 3 || !reels[x]?.length) {
      throw new RangeError("each visible reel must have three rows and a non-empty strip");
    }
  }

  const hits = Array.from({ length: 5 }, () => [false, false, false]);
  for (const cell of cleared) {
    const [x, y] = cell;
    if (!Number.isInteger(x) || !Number.isInteger(y) || x < 0 || x >= 5 || y < 0 || y >= 3) {
      throw new RangeError("cleared cell is outside the 5x3 grid");
    }
    hits[x][y] = true;
  }

  for (let x = 0; x < 5; x++) {
    const col = grid[x];
    let removed = 0;
    for (let y = 0; y < 3; y++) {
      if (!hits[x][y]) continue;
      for (let i = 0; i < y; i++) col[y - i] = col[y - i - 1];
      removed++;
    }
    seed[x] -= removed;
    for (let y = 0; y < removed; y++) {
      col[y] = reelAt(reels[x], seed[x] + y);
    }
  }
  return { grid, seed };
}
