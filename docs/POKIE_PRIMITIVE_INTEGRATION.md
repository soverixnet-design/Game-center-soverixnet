# POKIE Core integration — isolated Super Ace ID49 practice engine

Implemented on `super-ace-id49-engine-20261229`. This is a separate, unmerged branch and is not deployed.

## Third-party engine actually used

- Dependency: `@fromstan/pokie-core@2.0.10`
- License: ISC (retain the package's license notice when distributing it).
- Runtime: Node.js >=22.12.0.
- POKIE owns reel generation, left-to-right ways evaluation, wild substitution, scatter-position analysis, and the bounded cascade loop.
- The adapter uses `VideoSlotConfig`, `SymbolsSequence`, `SymbolsCombinationsGenerator`, `WaysWinCalculator`, `VideoSlotWinCalculator`, `CascadingSpinResolver`, `CascadeGridTransformer`, and `VideoSlotWithFreeGamesConfig`.
- Cascade refills are supplied through POKIE's `CascadeRefillProviding` interface. The adapter keeps Golden Card and Big Joker transformations in that refill policy.
- Injected random source is used for reel-strip shuffling, reel stops and feature refill decisions; POKIE's ambient `Math.random()` defaults are not used by this adapter.

## Integration boundaries

POKIE's authored FeatureChainSession intentionally rejects the combination of Free Games with its newer cascade feature-chain rules. Therefore the project uses POKIE's public low-level `CascadingSpinResolver` directly and keeps free-spin session progression in a small isolated adapter. This does not reimplement POKIE's cascade algorithm.

A neutral technical paytable is configured only so POKIE can emit winning positions to the cascade resolver. It is not exposed as a player payout and must not be used for settlement. The public JILI paytable, reel strips and symbol weights are not recovered, so payout/RTP calculation remains disabled.

## Validation

CI installs the pinned POKIE Core package and runs:
- repository catalogue validation;
- all `services/*.test.mjs` tests, including adapter ways/cascade tests and ID49 practice tests.

## Safety and scope

- Practice-only: no verified original paytable/reel strips/weight model is available.
- No payout settlement, wallet debit/credit, ledger, live bet, production API, Sharika D1, or real-money operation.
- POKIE Core is a game-math library, not an RGS, production wallet, RNG certification, or regulatory approval.
- No old Super Ace code or older game engine is used as the source mechanics.
- No merge to main and no production deployment.
