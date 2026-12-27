import test from "node:test";
import assert from "node:assert/strict";
import {playRound,makeGrid,createRng} from "./engine.mjs";
test("grid has six columns and requested row count",()=>{const g=makeGrid(4,createRng(1));assert.equal(g.length,6);assert.ok(g.every(c=>c.length===4));});
test("round output is bounded and has valid board",()=>{const r=playRound({bet:10,rng:createRng(42)});assert.ok(r.rows>=3&&r.rows<=6);assert.equal(r.grid.length,6);assert.ok(r.totalWin>=0);});
test("invalid bet rejected",()=>{assert.throws(()=>playRound({bet:0}),/Invalid bet/);});
test("max ways is reported only at 6 rows",()=>{const r=playRound({bet:1,rows:6,rng:createRng(7)});assert.equal(r.waysAtMax,46656);});
test("free-spin rounds use multiplier and do not award another batch",()=>{const r=playRound({bet:1,rows:6,freeSpins:3,rng:createRng(123)});assert.equal(r.freeSpinMultiplier,2);assert.equal(r.freeSpinsAwarded,0);});
