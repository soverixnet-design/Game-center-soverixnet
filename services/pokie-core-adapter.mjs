import {
  CascadeGridTransformer,
  CascadingSpinResolver,
  Paytable,
  SelectedEvaluatorGroupWinAggregationPolicy,
  SymbolsCombinationsAnalyzer,
  SymbolsCombinationsGenerator,
  SymbolsSequence,
  VideoSlotConfig,
  VideoSlotWinCalculator,
  VideoSlotWithFreeGamesConfig,
  WaysWinCalculator,
} from '@fromstan/pokie-core';

const REELS = 5;
const ROWS = 4;
const MAX_REEL_STRIP = 10000;

function makeRandomSource(randomInt) {
  if (typeof randomInt !== 'function') throw new TypeError('Inject randomInt(max)');
  return {
    getRandomInt(min, max) {
      if (!Number.isSafeInteger(min) || !Number.isSafeInteger(max) || max <= min) {
        throw new RangeError('POKIE RNG bounds must be safe integers with max > min');
      }
      const value = randomInt(max - min);
      if (!Number.isSafeInteger(value) || value < 0 || value >= max - min) {
        throw new RangeError('randomInt(max) must return an integer in [0,max)');
      }
      return min + value;
    },
  };
}

/**
 * POKIE Core-backed 5x4 ways/scatter/free-game/cascade adapter.
 * POKIE owns reel generation, ways evaluation and the bounded cascade resolver.
 * The caller owns only the refill policy and game-specific symbol transformations.
 * This is not an original JILI math model or paytable.
 */
export function createPokieCoreAdapter({ config, randomInt }) {
  if (!config || !Array.isArray(config.symbols) || !config.weights) {
    throw new TypeError('symbols and weights are required');
  }
  const rng = makeRandomSource(randomInt);
  const totalWeight = config.symbols.reduce((sum, symbol) => {
    const weight = config.weights[symbol];
    if (!Number.isSafeInteger(weight) || weight <= 0) {
      throw new TypeError('positive integer symbol weights required');
    }
    return sum + weight;
  }, 0);
  if (!Number.isSafeInteger(totalWeight) || totalWeight > MAX_REEL_STRIP) {
    throw new RangeError(`total symbol weight must be <= ${MAX_REEL_STRIP}`);
  }

  let strips = [];
  const sequenceFactory = {
    generate(reelsNumber) {
      strips = Array.from({ length: reelsNumber }, () => {
        const strip = [];
        for (const symbol of config.symbols) {
          for (let count = 0; count < config.weights[symbol]; count++) strip.push(symbol);
        }
        return new SymbolsSequence().fromArray(strip).shuffle(rng);
      });
      return strips;
    },
  };

  const slotConfig = new VideoSlotConfig(undefined, sequenceFactory);
  slotConfig.setReelsNumber(REELS);
  slotConfig.setReelsSymbolsNumber(ROWS);
  slotConfig.setAvailableSymbols(config.symbols);
  const goldenSymbols = Object.keys(config.goldenSymbols ?? {});
  const wildSymbols = [...new Set([
    config.wildSymbol,
    config.littleJokerSymbol,
    config.bigJoker?.symbol,
    ...goldenSymbols,
  ].filter(Boolean))];
  slotConfig.setWildSymbols(wildSymbols);
  slotConfig.setScatterSymbols([config.scatterSymbol]);
  const wildSubstitutions = Object.fromEntries(
    Object.entries(config.goldenSymbols ?? {}).map(([gold, base]) => [gold, [base]]),
  );
  if (Object.keys(wildSubstitutions).length) slotConfig.setWildSubstitutions(wildSubstitutions);
  slotConfig.setSymbolsSequences(strips);

  // The cascade resolver needs positive win components to identify winning cells.
  // This deliberately neutral one-unit technical paytable is never returned as a payout.
  const availableBets = slotConfig.getAvailableBets();
  const technicalPaytable = Paytable.explicit(
    availableBets,
    config.payingSymbols,
    wildSymbols,
  );
  for (const symbol of config.payingSymbols) {
    for (let count = 3; count <= REELS; count++) {
      technicalPaytable.setPayoutForSymbol(symbol, count, 1);
    }
  }
  slotConfig.setPaytable(technicalPaytable);

  const freeGamesConfig = new VideoSlotWithFreeGamesConfig(slotConfig);
  for (let count = 3; count <= REELS * ROWS; count++) {
    freeGamesConfig.setFreeGamesForScatters(
      config.scatterSymbol,
      count,
      count >= 3 ? config.freeSpinsAward : 0,
    );
  }

  const generator = new SymbolsCombinationsGenerator(slotConfig, rng);
  const waysCalculator = new WaysWinCalculator(slotConfig);
  const winCalculator = new VideoSlotWinCalculator(
    slotConfig,
    undefined,
    undefined,
    undefined,
    undefined,
    waysCalculator,
    { aggregationPolicy: new SelectedEvaluatorGroupWinAggregationPolicy('ways') },
  );
  const gridTransformer = new CascadeGridTransformer();

  function evaluateWays(grid) {
    const normalized = grid.map(reel => reel.map(symbol =>
      config.goldenSymbols?.[symbol] ?? symbol,
    ));
    const wins = [];
    for (const symbol of config.payingSymbols) {
      const result = SymbolsCombinationsAnalyzer.getWaysForSymbol(
        normalized,
        symbol,
        wildSymbols,
      );
      if (result.reelsMatched < 3 || result.waysCount < 1) continue;
      const goldenPositions = [];
      for (const [reel, row] of result.positions) {
        if (config.goldenSymbols?.[grid[reel][row]] === symbol) {
          goldenPositions.push([reel, row]);
        }
      }
      wins.push({
        symbol,
        matchedReels: result.reelsMatched,
        ways: result.waysCount,
        positions: result.positions,
        goldenPositions,
      });
    }
    return wins;
  }

  return {
    generateGrid() {
      return generator.generateSymbolsCombination().toMatrix();
    },
    drawSymbol(reel) {
      const sequence = strips[reel];
      return sequence.getSymbol(rng.getRandomInt(0, sequence.getSize()));
    },
    evaluateWays,
    countScatters(grid) {
      return SymbolsCombinationsAnalyzer.getScatterSymbolsPositions(
        grid,
        config.scatterSymbol,
      ).length;
    },
    freeGamesForScatterCount(count) {
      return freeGamesConfig.getFreeGamesForScatters(config.scatterSymbol, count);
    },
    resolveCascades({ initialGrid, maxSteps, onCascade }) {
      if (!Number.isSafeInteger(maxSteps) || maxSteps < 1 || maxSteps > 100) {
        throw new RangeError('maxSteps must be 1..100');
      }
      const goldenConversions = new Map();
      const bigJokerSpreads = new Map();
      const refillProvider = {
        getRefillSymbols(screen, removedPositions, stepIndex) {
          const removedByReel = Array.from({ length: REELS }, () => []);
          for (const [reel, row] of removedPositions) removedByReel[reel].push(row);
          const refill = removedByReel.map((rows, reel) => {
            const converted = rows.filter(row => config.goldenSymbols?.[screen[reel][row]]);
            const symbols = Array.from({ length: rows.length }, () => thisAdapter.drawSymbol(reel));
            for (let i = 0; i < converted.length; i++) symbols[i] = config.wildSymbol;
            goldenConversions.set(stepIndex, [
              ...(goldenConversions.get(stepIndex) ?? []),
              ...converted.map(row => [reel, row]),
            ]);
            return symbols;
          });

          const bigJoker = config.bigJoker;
          const jokerTriggered = Boolean(bigJoker) && removedPositions.some(
            ([reel, row]) => screen[reel][row] === bigJoker.symbol,
          );
          const spread = [];
          if (jokerTriggered) {
            const candidates = [];
            for (const reel of bigJoker.eligibleReels) {
              for (let row = 0; row < refill[reel].length; row++) {
                candidates.push([reel, row]);
              }
            }
            const pool = [...candidates];
            for (let i = 0; i < Math.min(bigJoker.copyCount, pool.length); i++) {
              const index = randomInt(pool.length);
              if (!Number.isSafeInteger(index) || index < 0 || index >= pool.length) {
                throw new RangeError('randomInt(max) must return an integer in [0,max)');
              }
              const [reel, row] = pool.splice(index, 1)[0];
              refill[reel][row] = config.wildSymbol;
              spread.push([reel, row]);
            }
          }
          bigJokerSpreads.set(stepIndex, spread);
          return refill;
        },
      };
      const thisAdapter = this;
      const resolver = new CascadingSpinResolver(
        winCalculator.getWinEvaluationPipeline(),
        slotConfig,
        refillProvider,
        gridTransformer,
        { maxCascadeSteps: maxSteps, onMaxCascadeStepsExceeded: 'stop' },
      );
      const result = resolver.resolve(initialGrid, availableBets[0]);
      const cascades = result.getCascadeSteps().map((step, index) => {
        const before = step.getScreen();
        const removedPositions = step.getRemovedPositions();
        const refillSymbols = step.getRefillSymbols();
        const after = gridTransformer.collapseAndRefill(before, removedPositions, refillSymbols);
        const wins = evaluateWays(before);
        const bigJokerTriggered = Boolean(config.bigJoker) && removedPositions.some(
          ([reel, row]) => before[reel][row] === config.bigJoker.symbol,
        );
        const cascade = {
          cascadeIndex: index + 1,
          gridBefore: before,
          wins,
          removedPositions,
          goldenConvertedPositions: goldenConversions.get(index) ?? [],
          bigJokerTriggered,
          bigJokerSpreadPositions: bigJokerSpreads.get(index) ?? [],
          gridAfter: after,
        };
        onCascade?.(cascade);
        return cascade;
      });
      return {
        cascades,
        finalGrid: result.getFinalScreen(),
        maxStepsReached: Boolean(result.getMetadata().maxCascadeStepsExceeded),
      };
    },
    engine: '@fromstan/pokie-core@2.0.10',
  };
}
