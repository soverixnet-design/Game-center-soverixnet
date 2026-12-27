const http = require("node:http");
const fs = require("node:fs");
const path = require("node:path");
const { randomInt, randomUUID } = require("node:crypto");

const PORT = Number(process.env.PORT || 8787);
const START_BALANCE = 10000;
const MULTIPLIERS = [12, 5, 2, 1.2, 0.6, 0.3, 0.6, 1.2, 2, 5, 12];
const DATA_DIR = process.env.DATA_DIR || path.join(__dirname, "data");
const DATA_FILE = path.join(DATA_DIR, "state.json");
const balances = new Map();
const rounds = new Map();
let writeQueue = Promise.resolve();

function loadState() {
  try {
    const state = JSON.parse(fs.readFileSync(DATA_FILE, "utf8"));
    for (const [player, balance] of Object.entries(state.balances || {})) {
      if (Number.isSafeInteger(balance) && balance >= 0) balances.set(player, balance);
    }
    for (const round of (state.rounds || []).slice(-500)) {
      if (round && typeof round.id === "string") rounds.set(round.id, round);
    }
  } catch (error) {
    if (error.code !== "ENOENT") console.error("Could not load demo state:", error.message);
  }
}
function persistState() {
  const snapshot = JSON.stringify({
    balances: Object.fromEntries(balances),
    rounds: [...rounds.values()].slice(-500)
  });
  writeQueue = writeQueue.then(async () => {
    await fs.promises.mkdir(DATA_DIR, { recursive: true });
    const temp = DATA_FILE + ".tmp";
    await fs.promises.writeFile(temp, snapshot, { mode: 0o600 });
    await fs.promises.rename(temp, DATA_FILE);
  });
  return writeQueue;
}
function resolveOutcome() {
  const slot = randomInt(0, MULTIPLIERS.length);
  return { slot, multiplier: MULTIPLIERS[slot] };
}
function json(res, status, body) {
  res.writeHead(status, { "content-type": "application/json; charset=utf-8", "cache-control": "no-store", "access-control-allow-origin": "*" });
  res.end(JSON.stringify(body));
}
function readBody(req) {
  return new Promise((resolve, reject) => {
    let data = "";
    req.on("data", chunk => { data += chunk; if (data.length > 8192) reject(new Error("payload too large")); });
    req.on("end", () => { try { resolve(JSON.parse(data || "{}")); } catch { reject(new Error("invalid JSON")); } });
    req.on("error", reject);
  });
}
loadState();
const server = http.createServer(async (req, res) => {
  if (req.method === "OPTIONS") { res.writeHead(204, { "access-control-allow-origin": "*", "access-control-allow-methods": "GET,POST,OPTIONS", "access-control-allow-headers": "content-type" }); return res.end(); }
  const url = new URL(req.url, "http://localhost");
  if (req.method === "GET" && url.pathname === "/api/state") {
    const player = (url.searchParams.get("player") || "demo").slice(0, 40);
    if (!balances.has(player)) { balances.set(player, START_BALANCE); await persistState(); }
    return json(res, 200, { player, balance: balances.get(player), multipliers: MULTIPLIERS, recent: [...rounds.values()].filter(r => r.player === player).slice(-10).reverse() });
  }
  if (req.method === "POST" && url.pathname === "/api/play") {
    try {
      const body = await readBody(req);
      const player = String(body.player || "demo").slice(0, 40);
      const bet = Number(body.bet);
      if (!Number.isSafeInteger(bet) || bet < 1 || bet > 1000) return json(res, 400, { error: "Bet must be a whole number from 1 to 1000." });
      if (!balances.has(player)) balances.set(player, START_BALANCE);
      const balance = balances.get(player);
      if (bet > balance) return json(res, 409, { error: "Insufficient demo coins.", balance });
      const { slot, multiplier } = resolveOutcome();
      const payout = Math.floor(bet * multiplier);
      const nextBalance = balance - bet + payout;
      balances.set(player, nextBalance);
      const round = { id: randomUUID(), player, bet, slot, multiplier, payout, net: payout - bet, balance: nextBalance, at: new Date().toISOString() };
      rounds.set(round.id, round);
      await persistState();
      return json(res, 200, round);
    } catch (error) { return json(res, 500, { error: error.message || "Could not save demo round." }); }
  }
  if (req.method === "GET" && url.pathname === "/") {
    res.writeHead(200, { "content-type": "text/html; charset=utf-8" });
    return fs.createReadStream(path.join(__dirname, "public", "index.html")).pipe(res);
  }
  res.writeHead(404, { "content-type": "text/plain" }); res.end("Not found");
});
if (require.main === module) server.listen(PORT, () => console.log("Plinko Football running on :" + PORT));
module.exports = { MULTIPLIERS, resolveOutcome, server, loadState, persistState, balances, rounds };
