// Independent Super Ace-style 5x4 mechanics scaffold for FREE PRACTICE only.
// Not JILI's original server logic. No wallet debit or payout settlement.
const REELS = 5, ROWS = 4;
function assertConfig(c) {
  if (!c || !Array.isArray(c.symbols) || c.symbols.length < 3) throw new TypeError('symbols required');
  if (!c.weights || typeof c.weights !== 'object') throw new TypeError('weights required');
  for (const s of c.symbols) if (!Number.isSafeInteger(c.weights[s]) || c.weights[s] <= 0) throw new TypeError('positive integer symbol weights required');
  if (!c.wildSymbol || !c.scatterSymbol || !c.symbols.includes(c.wildSymbol) || !c.symbols.includes(c.scatterSymbol)) throw new TypeError('configured wild/scatter symbols required');
  if (!Array.isArray(c.payingSymbols) || c.payingSymbols.some(s => !c.symbols.includes(s) || s === c.wildSymbol || s === c.scatterSymbol)) throw new TypeError('valid payingSymbols required');
  if (!Number.isSafeInteger(c.freeSpinsAward) || c.freeSpinsAward < 1) throw new TypeError('freeSpinsAward must be positive');
}
function draw(c, rng) {
  const total = c.symbols.reduce((n,s) => n + c.weights[s], 0), ticket = rng(total);
  if (!Number.isSafeInteger(ticket) || ticket < 0 || ticket >= total) throw new RangeError('randomInt(max) must return an integer in [0,max)');
  let cursor = ticket;
  for (const s of c.symbols) { cursor -= c.weights[s]; if (cursor < 0) return s; }
  throw new Error('weighted draw failed');
}
function makeGrid(c,rng) { return Array.from({length:REELS},()=>Array.from({length:ROWS},()=>draw(c,rng))); }
function evaluateWays(grid,c) {
  const wins=[];
  for (const symbol of c.payingSymbols) {
    let ways=1, matchedReels=0; const positions=[];
    for (let reel=0;reel<REELS;reel++) {
      const rows=[];
      for(let row=0;row<ROWS;row++) if(grid[reel][row]===symbol || grid[reel][row]===c.wildSymbol) rows.push(row);
      if(!rows.length) break;
      matchedReels++; ways*=rows.length;
      for(const row of rows) positions.push([reel,row]);
    }
    if(matchedReels>=3) wins.push({symbol,matchedReels,ways,positions});
  }
  return wins;
}
function getCascadeMultiplier(config, gameMode, cascadeIndex) {
  const ladder = config.multiplierLadders?.[gameMode];
  if (!ladder) return null;
  if (!Array.isArray(ladder) || ladder.length === 0 || ladder.some(n => !Number.isFinite(n) || n <= 0)) {
    throw new TypeError(`multiplierLadders.${gameMode} must be a non-empty array of positive numbers`);
  }
  return ladder[Math.min(cascadeIndex - 1, ladder.length - 1)];
}
function collapseAndRefill(grid,positions,c,rng) {
  const remove=new Set(positions.map(([reel,row])=>reel+':'+row));
  for(let reel=0;reel<REELS;reel++) {
    const survivors=grid[reel].filter((_,row)=>!remove.has(reel+':'+row));
    const refill=Array.from({length:ROWS-survivors.length},()=>draw(c,rng));
    grid[reel]=[...refill,...survivors];
  }
}
export function runSuperAcePracticeRound({config,randomInt,maxCascades=20,gameMode='base'}) {
  assertConfig(config);
  if(typeof randomInt!=='function') throw new TypeError('Inject a cryptographically secure randomInt(max)');
  if(!Number.isSafeInteger(maxCascades)||maxCascades<1||maxCascades>100) throw new RangeError('maxCascades must be 1..100');
  if (!['base','free'].includes(gameMode)) throw new TypeError('gameMode must be base or free');\n  const grid=makeGrid(config,randomInt), scatterCount=grid.flat().filter(s=>s===config.scatterSymbol).length;
  const freeSpinsAwarded=scatterCount>=3?config.freeSpinsAward:0, cascades=[];
  for(let step=0;step<maxCascades;step++) {
    const wins=evaluateWays(grid,config); if(!wins.length) break;
    const unique=new Map();
    for(const win of wins) for(const [reel,row] of win.positions) unique.set(reel+':'+row,[reel,row]);
    const positions=[...unique.values()];
    cascades.push({cascadeIndex:step+1,multiplier:getCascadeMultiplier(config,gameMode,step+1),wins,removedPositions:positions});
    collapseAndRefill(grid,positions,config,randomInt);
  }
  return {gameId:49,gameMode,gridSize:{reels:REELS,rows:ROWS},initialScatterCount:scatterCount,freeSpinsAwarded,cascades,finalGrid:grid,settlement:'NOT_CALCULATED_PAYTABLE_REQUIRED',wallet:'NOT_TOUCHED'};
}
export const SUPER_ACE_ID49_GRID=Object.freeze({reels:REELS,rows:ROWS});
