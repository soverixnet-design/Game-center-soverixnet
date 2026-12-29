import { drawWeightedSymbol, evaluateLeftToRightWays, resolveCascades } from './slot-engine-primitives.mjs';
// Independent Super Ace-style 5x4 mechanics scaffold for FREE PRACTICE only.
// Not JILI's original server logic. No wallet debit or payout settlement.
const REELS = 5, ROWS = 4;

function assertConfig(c) {
  if (!c || !Array.isArray(c.symbols) || c.symbols.length < 3) throw new TypeError('symbols required');
  if (!c.weights || typeof c.weights !== 'object') throw new TypeError('weights required');
  for (const s of c.symbols) if (!Number.isSafeInteger(c.weights[s]) || c.weights[s] <= 0) throw new TypeError('positive integer symbol weights required');
  if (!c.wildSymbol || !c.scatterSymbol || !c.symbols.includes(c.wildSymbol) || !c.symbols.includes(c.scatterSymbol)) throw new TypeError('configured wild/scatter symbols required');
  if (!Array.isArray(c.payingSymbols) || c.payingSymbols.some(s => !c.symbols.includes(s) || s === c.wildSymbol || s === c.scatterSymbol)) throw new TypeError('valid payingSymbols required');
  if (c.littleJokerSymbol !== undefined && (!c.symbols.includes(c.littleJokerSymbol) || c.littleJokerSymbol === c.wildSymbol || c.littleJokerSymbol === c.scatterSymbol || c.payingSymbols.includes(c.littleJokerSymbol) || Object.hasOwn(c.goldenSymbols ?? {}, c.littleJokerSymbol))) throw new TypeError('littleJokerSymbol must be a configured non-paying, non-wild, non-scatter symbol');
  if (!Number.isSafeInteger(c.freeSpinsAward) || c.freeSpinsAward < 1) throw new TypeError('freeSpinsAward must be positive');
  if (c.goldenSymbols !== undefined) {
    if (!c.goldenSymbols || typeof c.goldenSymbols !== 'object' || Array.isArray(c.goldenSymbols)) throw new TypeError('goldenSymbols must map golden symbols to paying symbols');
    for (const [gold, base] of Object.entries(c.goldenSymbols)) {
      if (!c.symbols.includes(gold) || !c.payingSymbols.includes(base)) throw new TypeError('goldenSymbols must map configured symbols to payingSymbols');
    }
    if (!Array.isArray(c.goldenSymbolReels) || c.goldenSymbolReels.length === 0 || c.goldenSymbolReels.some(n => !Number.isSafeInteger(n) || n < 0 || n >= REELS) || new Set(c.goldenSymbolReels).size !== c.goldenSymbolReels.length) throw new TypeError('goldenSymbolReels must explicitly list unique zero-based reel indexes');
  }
  if (c.freeSpinRetriggerAward !== undefined && (!Number.isSafeInteger(c.freeSpinRetriggerAward) || c.freeSpinRetriggerAward < 1)) throw new TypeError('freeSpinRetriggerAward must be a positive integer');
  if (c.bigJoker !== undefined) {
    const b = c.bigJoker;
    if (!b || typeof b !== 'object' || Array.isArray(b) || !c.symbols.includes(b.symbol) || b.symbol === c.wildSymbol || b.symbol === c.littleJokerSymbol || b.symbol === c.scatterSymbol || c.payingSymbols.includes(b.symbol) || Object.hasOwn(c.goldenSymbols ?? {}, b.symbol)) throw new TypeError('bigJoker.symbol must be a configured non-wild, non-scatter symbol');
    if (!Number.isSafeInteger(b.copyCount) || b.copyCount < 1 || b.copyCount > 4) throw new TypeError('bigJoker.copyCount must be 1..4 (third-party described maximum; exact original count remains unverified)');
    if (!Array.isArray(b.eligibleReels) || b.eligibleReels.length === 0 || b.eligibleReels.some(n => !Number.isSafeInteger(n) || n < 0 || n >= REELS) || new Set(b.eligibleReels).size !== b.eligibleReels.length) throw new TypeError('bigJoker.eligibleReels must explicitly list unique zero-based reel indexes 0..4');
  }
}
function draw(c, rng, reel) {
  const eligibleSymbols = c.goldenSymbols && Array.isArray(c.goldenSymbolReels) && !c.goldenSymbolReels.includes(reel)
    ? c.symbols.filter(s => !Object.hasOwn(c.goldenSymbols, s)) : c.symbols;
  return drawWeightedSymbol(eligibleSymbols, c.weights, rng);
}
function makeGrid(c,rng) { return Array.from({length:REELS},(_,reel)=>Array.from({length:ROWS},()=>draw(c,rng,reel))); }
function evaluateWays(grid,c) {
  return evaluateLeftToRightWays(grid, {
    payingSymbols: c.payingSymbols,
    wildSymbol: c.wildSymbol,
    littleJokerSymbol: c.littleJokerSymbol,
    bigJokerSymbol: c.bigJoker?.symbol,
    goldenSymbols: c.goldenSymbols,
  });
}
function getCascadeMultiplier(config, gameMode, cascadeIndex) {
  const ladder = config.multiplierLadders?.[gameMode];
  if (!ladder) return null;
  if (!Array.isArray(ladder) || ladder.length === 0 || ladder.some(n => !Number.isFinite(n) || n <= 0)) {
    throw new TypeError(`multiplierLadders.${gameMode} must be a non-empty array of positive numbers`);
  }
  return ladder[Math.min(cascadeIndex - 1, ladder.length - 1)];
}
function collapseAndRefill(grid,positions,goldenPositions,c,rng) {
  const remove=new Set(positions.map(([reel,row])=>reel+':'+row));
  const convert=new Set(goldenPositions.map(([reel,row])=>reel+':'+row));
  for(let reel=0;reel<REELS;reel++) {
    const survivors=grid[reel].filter((_,row)=>!remove.has(reel+':'+row));
    const converted=grid[reel].filter((_,row)=>convert.has(reel+':'+row)).map(()=>c.wildSymbol);
    const refill=Array.from({length:ROWS-survivors.length-converted.length},()=>draw(c,rng,reel));
    grid[reel]=[...refill,...survivors,...converted];
  }
}
function spreadBigJokerWilds(grid, config, randomInt) {
  const b = config.bigJoker;
  if (!b) return [];
  const candidates = [];
  for (const reel of b.eligibleReels) {
    for (let row = 0; row < ROWS; row++) {
      if (grid[reel][row] !== config.wildSymbol && grid[reel][row] !== config.littleJokerSymbol && grid[reel][row] !== b.symbol && grid[reel][row] !== config.scatterSymbol) candidates.push([reel,row]);
    }
  }
  const chosen = [];
  const pool = [...candidates];
  for (let i = 0; i < Math.min(b.copyCount, pool.length); i++) {
    const index = randomInt(pool.length);
    if (!Number.isSafeInteger(index) || index < 0 || index >= pool.length) throw new RangeError('randomInt(max) must return an integer in [0,max)');
    const [reel,row] = pool.splice(index,1)[0];
    grid[reel][row] = config.wildSymbol;
    chosen.push([reel,row]);
  }
  return chosen;
}
export function runSuperAcePracticeRound({config,randomInt,maxCascades=20,gameMode='base'}) {
  assertConfig(config);
  if(typeof randomInt!=='function') throw new TypeError('Inject a cryptographically secure randomInt(max)');
  if(!Number.isSafeInteger(maxCascades)||maxCascades<1||maxCascades>100) throw new RangeError('maxCascades must be 1..100');
  if (!['base','free'].includes(gameMode)) throw new TypeError('gameMode must be base or free');
  const grid=makeGrid(config,randomInt), scatterCount=grid.flat().filter(s=>s===config.scatterSymbol).length;
  const freeSpinsAwarded=gameMode==='base' && scatterCount>=3?config.freeSpinsAward:0;
  const freeSpinsRetriggered=gameMode==='free' && scatterCount>=3?(config.freeSpinRetriggerAward ?? 5):0;
  const resolved = resolveCascades({
    initialGrid: grid,
    maxSteps: maxCascades,
    evaluate: currentGrid => evaluateWays(currentGrid, config),
    applyCascade: (currentGrid, wins, step) => {
      const unique = new Map(), goldenUnique = new Map();
      for (const win of wins) {
        for (const [reel,row] of win.positions) unique.set(reel+':'+row,[reel,row]);
        for (const [reel,row] of win.goldenPositions) goldenUnique.set(reel+':'+row,[reel,row]);
      }
      const positions = [...unique.values()], goldenPositions = [...goldenUnique.values()];
      const bigJokerTriggered = Boolean(config.bigJoker) && positions.some(([reel,row]) => currentGrid[reel][row] === config.bigJoker.symbol);
      const cascade = {cascadeIndex:step+1,multiplier:getCascadeMultiplier(config,gameMode,step+1),gridBefore:currentGrid.map(reel=>[...reel]),wins,removedPositions:positions,goldenConvertedPositions:goldenPositions,bigJokerTriggered,bigJokerSpreadPositions:[]};
      collapseAndRefill(currentGrid,positions,goldenPositions,config,randomInt);
      if (bigJokerTriggered) cascade.bigJokerSpreadPositions = spreadBigJokerWilds(currentGrid,config,randomInt);
      cascade.gridAfter = currentGrid.map(reel=>[...reel]);
      return cascade;
    },
  });
  const cascades = resolved.cascades;
  return {auditVersion:1,gameId:49,gameMode,gridSize:{reels:REELS,rows:ROWS},initialGrid:grid.map(reel=>[...reel]),initialScatterCount:scatterCount,freeSpinsAwarded,freeSpinsRetriggered,cascades,finalGrid:resolved.finalGrid,maxCascadesReached:resolved.maxStepsReached,settlement:'NOT_CALCULATED_PAYTABLE_REQUIRED',wallet:'NOT_TOUCHED'};
}

/**
 * Runs a complete practice session: paid/base spins first, then each awarded
 * free spin, including retriggers. This is a mechanics simulator only:
 * no stake, balance, payout, or wallet operation is performed.
 */
export function runSuperAcePracticeSession({config,randomInt,baseSpins=1,maxCascades=20,maxFreeSpins=1000}) {
  assertConfig(config);
  if (typeof randomInt !== 'function') throw new TypeError('Inject a cryptographically secure randomInt(max)');
  if (!Number.isSafeInteger(baseSpins) || baseSpins < 1 || baseSpins > 100) throw new RangeError('baseSpins must be 1..100');
  if (!Number.isSafeInteger(maxFreeSpins) || maxFreeSpins < 0 || maxFreeSpins > 10000) throw new RangeError('maxFreeSpins must be 0..10000');
  const rounds = [];
  let freeSpinsAwarded = 0, freeSpinsRetriggered = 0, freeSpinsPlayed = 0;
  for (let i = 0; i < baseSpins; i++) {
    const round = runSuperAcePracticeRound({config,randomInt,maxCascades,gameMode:'base'});
    rounds.push({sequence:rounds.length+1,phase:'base',...round});
    freeSpinsAwarded += round.freeSpinsAwarded;
  }
  let pendingFreeSpins = freeSpinsAwarded;
  while (pendingFreeSpins > 0 && freeSpinsPlayed < maxFreeSpins) {
    pendingFreeSpins--;
    const round = runSuperAcePracticeRound({config,randomInt,maxCascades,gameMode:'free'});
    rounds.push({sequence:rounds.length+1,phase:'free',...round});
    freeSpinsPlayed++;
    freeSpinsRetriggered += round.freeSpinsRetriggered;
    pendingFreeSpins += round.freeSpinsRetriggered;
  }
  return {
    gameId:49,
    rounds,
    baseSpinsPlayed:baseSpins,
    freeSpinsAwarded,
    freeSpinsRetriggered,
    freeSpinsPlayed,
    freeSpinsRemaining:pendingFreeSpins,
    freeSpinLimitReached:pendingFreeSpins > 0,
    settlement:'NOT_CALCULATED_PAYTABLE_REQUIRED',
    wallet:'NOT_TOUCHED',
  };
}

export const SUPER_ACE_ID49_GRID=Object.freeze({reels:REELS,rows:ROWS});

 
// Public rule reference extracted from the independent review and JILI's public product page.
// Secondary-review values are reference defaults only; this is not a certified JILI math model.
export const SUPER_ACE_ID49_PUBLIC_RULE_REFERENCE = Object.freeze({
  freeSpinsAward: 10,
  freeSpinRetriggerAward: 5,
  multiplierLadders: Object.freeze({
    base: Object.freeze([1, 2, 3, 5]),
    free: Object.freeze([2, 4, 6, 10]),
  }),
  goldenSymbolReels: Object.freeze([1, 2, 3]), // reels 2, 3, 4 in one-based display
  bigJoker: Object.freeze({ maxCopyCount: 4 }), // exact eligible reels are not established by this source
  // No complete authoritative paytable is available; payout factors are deliberately omitted.
  maxWinMultiple: 10000,
  payoutStatus: 'REFERENCE_ONLY_INCOMPLETE_PAYTABLE',
});


/**
 * Bounded deterministic practice simulation for distribution diagnostics.
 * Reports observed symbols/features only; it never estimates RTP or payouts.
 */
export function runSuperAcePracticeSimulation({config,randomInt,rounds=1000,maxCascades=20}) {
  assertConfig(config);
  if (typeof randomInt !== 'function') throw new TypeError('Inject a cryptographically secure randomInt(max)');
  if (!Number.isSafeInteger(rounds) || rounds < 1 || rounds > 100000) throw new RangeError('rounds must be 1..100000');
  const initialSymbolCounts = Object.fromEntries(config.symbols.map(symbol => [symbol, 0]));
  const scatterHistogram = {};
  const cascadeHistogram = {};
  let freeSpinTriggers = 0, roundsWithCascades = 0, maxCascadeCapReached = 0;
  for (let i = 0; i < rounds; i++) {
    const round = runSuperAcePracticeRound({config,randomInt,maxCascades,gameMode:'base'});
    for (const symbol of round.initialGrid.flat()) initialSymbolCounts[symbol]++;
    scatterHistogram[round.initialScatterCount] = (scatterHistogram[round.initialScatterCount] ?? 0) + 1;
    cascadeHistogram[round.cascades.length] = (cascadeHistogram[round.cascades.length] ?? 0) + 1;
    if (round.freeSpinsAwarded > 0) freeSpinTriggers++;
    if (round.cascades.length > 0) roundsWithCascades++;
    if (round.maxCascadesReached) maxCascadeCapReached++;
  }
  return {
    gameId:49,
    rounds,
    initialSymbolCounts,
    scatterHistogram,
    cascadeHistogram,
    freeSpinTriggers,
    freeSpinTriggerRate: freeSpinTriggers / rounds,
    roundsWithCascades,
    maxCascadeCapReached,
    payoutMetrics:'OMITTED_NO_VERIFIED_PAYTABLE',
    rtp:'NOT_ESTIMATED',
    wallet:'NOT_TOUCHED',
  };
}
