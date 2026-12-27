const http = require("node:http");
const fs = require("node:fs");
const path = require("node:path");
const { randomInt, randomUUID } = require("node:crypto");

const PORT = Number(process.env.PORT || 8787);
const START_BALANCE = 10000;
const MULTIPLIERS = [12, 5, 2, 1.2, 0.6, 0.3, 0.6, 1.2, 2, 5, 12];
const balances = new Map();
const rounds = new Map();

function resolveOutcome() {
  // Server-side outcome generation; the browser never chooses its payout slot.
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
const server = http.createServer(async (req, res) => {
  if (req.method === "OPTIONS") { res.writeHead(204, { "access-control-allow-origin": "*", "access-control-allow-methods": "GET,POST,OPTIONS", "access-control-allow-headers": "content-type" }); return res.end(); }
  const url = new URL(req.url, "http://localhost");
  if (req.method === "GET" && url.pathname === "/api/state") {
    const player = url.searchParams.get("player") || "demo";
    if (!balances.has(player)) balances.set(player, START_BALANCE);
    return json(res, 200, { player, balance: balances.get(player), multipliers: MULTIPLIERS, recent: [...rounds.values()].slice(-10).reverse() });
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
      return json(res, 200, round);
    } catch (error) { return json(res, 400, { error: error.message || "Bad request" }); }
  }
  if (req.method === "GET" && url.pathname === "/") {
    res.writeHead(200, { "content-type": "text/html; charset=utf-8" });
    return fs.createReadStream(path.join(__dirname, "public", "index.html")).pipe(res);
  }
  res.writeHead(404, { "content-type": "text/plain" }); res.end("Not found");
});
if (require.main === module) server.listen(PORT, () => console.log("Plinko Football running on :" + PORT));
module.exports = { MULTIPLIERS, resolveOutcome, server };
