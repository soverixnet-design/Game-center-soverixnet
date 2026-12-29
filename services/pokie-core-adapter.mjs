import {
  SymbolsCombinationsAnalyzer,
  SymbolsCombinationsGenerator,
  SymbolsSequence,
  VideoSlotConfig,
  VideoSlotWithFreeGamesConfig,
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
 * Builds a POKIE Core-backed 5x4 ways/scatter/free-game adapter.
 * Reel strips are constructed from explicitly supplied weights and shuffled
 * with the caller's RNG; POKIE's ambient Math.random defaults are never used.
 * This is a mechanics adapter, not an original JILI math model or paytable.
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
  // Inject the strip generator so POKIE never falls back to ambient Math.random
  // during VideoSlotConfig's automatic sequence regeneration.
  const slotConfig = new VideoSlotConfig(undefined, sequenceFactory);
  slotConfig.setReelsNumber(REELS);
  slotConfig.setReelsSymbolsNumber(ROWS);
  slotConfig.setAvailableSymbols(config.symbols);
  const wildSymbols = [...new Set([
    config.wildSymbol,
    config.littleJokerSymbol,
    config.bigJoker?.symbol,
  ].filter(Boolean))];
  slotConfig.setWildSymbols(wildSymbols);
  slotConfig.setScatterSymbols([config.scatterSymbol]);
  slotConfig.setSymbolsSequences(strips);

  const freeGamesConfig = new VideoSlotWithFreeGamesConfig(slotConfig);
  for (let count = 3; count <= REELS * ROWS; count++) {
    freeGamesConfig.setFreeGamesForScatters(
      config.scatterSymbol,
      count,
      count >= 3 ? config.freeSpinsAward : 0,
    );
  }

  const generator = new SymbolsCombinationsGenerator(slotConfig, rng);
  return {
    generateGrid() {
      return generator.generateSymbolsCombination().toMatrix();
    },
    drawSymbol(reel) {
      const sequence = strips[reel];
      return sequence.getSymbol(rng.getRandomInt(0, sequence.getSize()));
    },
    evaluateWays(grid) {
      // Normalize documented special symbols into POKIE's symbol/wild model.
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
    },
    countScatters(grid) {
      return SymbolsCombinationsAnalyzer.getScatterSymbolsPositions(
        grid,
        config.scatterSymbol,
      ).length;
    },
    freeGamesForScatterCount(count) {
      return freeGamesConfig.getFreeGamesForScatters(config.scatterSymbol, count);
    },
    engine: '@fromstan/pokie-core@2.0.10',
  };
}
