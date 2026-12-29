import { describe, expect, it } from 'vitest';
import {
  ACTIVE_RTP, ACTIVE_REELS, REEL_SETS, evaluate, mulberry32,
  playBonus, playRound, type Grid,
} from '../src/engine';

const blank = (): Grid => Array.from({ length: 5 }, () => ['NINE', 'TEN', 'JACK']);

describe('Bumper Crop practice engine', () => {
  it('uses the upstream reference reel set and five reels', () => {
    expect(ACTIVE_RTP).toBe(95.548865);
    expect(ACTIVE_REELS).toHaveLength(5);
    expect(REEL_SETS).toHaveLength(12);
    expect(ACTIVE_REELS.every((reel) => reel.length > 0)).toBe(true);
  });

  it('scores five cows on the middle fixed line', () => {
    const grid: Grid = Array.from({ length: 5 }, () => ['NINE', 'COW', 'TEN']);
    expect(evaluate(grid).lineWins).toContainEqual(
      expect.objectContaining({ symbol: 'COW', count: 5, line: 0 }),
    );
  });

  it('allows a leading scarecrow to substitute on a line', () => {
    const grid = blank();
    for (const col of grid) col[1] = 'COW';
    grid[0][1] = 'SCARECROW';
    expect(evaluate(grid).lineWins).toContainEqual(
      expect.objectContaining({ symbol: 'COW', count: 5 }),
    );
  });

  it('pays three tractors as scatter and triggers the barn ladder', () => {
    const grid = blank();
    grid[0][0] = 'TRACTOR';
    grid[2][1] = 'TRACTOR';
    grid[4][2] = 'TRACTOR';
    const result = evaluate(grid);
    expect(result.scatterWin?.count).toBe(3);
    expect(result.scatterWin?.amount).toBeGreaterThan(0);
    expect(result.bonusTriggered).toBe(true);
  });

  it('does not trigger the barn ladder with fewer than three tractors', () => {
    const grid = blank();
    grid[0][0] = 'TRACTOR';
    grid[4][2] = 'TRACTOR';
    expect(evaluate(grid).bonusTriggered).toBe(false);
  });

  it('keeps bonus totals and revealed cells internally consistent across seeds', () => {
    for (let seed = 1; seed <= 100; seed++) {
      const bonus = playBonus(mulberry32(seed));
      expect(bonus.levelsReached).toBeGreaterThanOrEqual(1);
      expect(bonus.levelsReached).toBeLessThanOrEqual(5);
      expect(bonus.totalWin).toBe(bonus.pay * bonus.multiplier);
      expect(bonus.levels).toHaveLength(5);
      for (const level of bonus.levels) {
        expect(level.revealed).toBeGreaterThanOrEqual(0);
        expect(level.revealed).toBeLessThanOrEqual(level.cells.length);
      }
    }
  });

  it('keeps round totals consistent and respects the fall safety limit', () => {
    for (let seed = 1; seed <= 250; seed++) {
      const round = playRound(mulberry32(seed));
      expect(round.totalWin).toBeCloseTo(round.falls.reduce((sum, fall) => sum + fall.win, 0), 10);
      expect(round.cascades).toBe(round.falls.length - 1);
      expect(round.falls.length).toBeLessThanOrEqual(20);
      expect(round.finalGrid).toHaveLength(5);
      expect(round.finalGrid.every((column) => column.length === 3)).toBe(true);
    }
  });
});
