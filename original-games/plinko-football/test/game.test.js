const test = require("node:test");
const assert = require("node:assert/strict");
const { MULTIPLIERS, resolveOutcome } = require("../server");
test("board has eleven payout slots", () => assert.equal(MULTIPLIERS.length, 11));
test("multipliers are symmetric", () => assert.deepEqual(MULTIPLIERS, [...MULTIPLIERS].reverse()));
test("server outcome always maps to a valid slot", () => {
  for (let i=0;i<500;i++) {
    const r=resolveOutcome();
    assert.ok(Number.isInteger(r.slot) && r.slot>=0 && r.slot<11);
    assert.equal(r.multiplier, MULTIPLIERS[r.slot]);
  }
});
