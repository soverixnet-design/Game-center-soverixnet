import test from "node:test";
import assert from "node:assert/strict";
import { pushFall, reelAt } from "./cascade.mjs";

test("reelAt wraps positive and negative positions", () => {
  assert.equal(reelAt(["A", "B", "C"], 3), "A");
  assert.equal(reelAt(["A", "B", "C"], -1), "C");
});

test("cleared cells collapse and refill from the strip above", () => {
  const grid = Array.from({ length: 5 }, () => ["A", "B", "C"]);
  const reels = Array.from({ length: 5 }, () => ["0", "1", "2", "3", "4", "5"]);
  const seed = [2, 2, 2, 2, 2];

  pushFall(grid, seed, reels, [[0, 1], [0, 2], [2, 0]]);

  assert.deepEqual(grid[0], ["0", "1", "A"]);
  assert.deepEqual(seed[0], 0);
  assert.deepEqual(grid[1], ["A", "B", "C"]);
  assert.deepEqual(seed[1], 2);
  assert.deepEqual(grid[2], ["1", "B", "C"]);
  assert.deepEqual(seed[2], 1);
});

test("invalid coordinates are rejected", () => {
  const grid = Array.from({ length: 5 }, () => ["A", "B", "C"]);
  const reels = Array.from({ length: 5 }, () => ["A", "B", "C"]);
  assert.throws(() => pushFall(grid, [0, 0, 0, 0, 0], reels, [[5, 0]]), RangeError);
});
