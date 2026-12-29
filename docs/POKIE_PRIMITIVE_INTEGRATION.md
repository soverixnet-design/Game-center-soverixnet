# POKIE Core integration — isolated Super Ace ID49 practice engine

Implemented on `super-ace-id49-engine-20261229`. This is a separate, unmerged branch and is not deployed.

## Third-party engine actually used

- Dependency: `@fromstan/pokie-core@2.0.10`
- License: ISC (retain the package's license notice when distributing it).
- Runtime: Node.js >=22.12.0.
- Integration: `services/pokie-core-adapter.mjs` uses POKIE's `VideoSlotConfig`, `SymbolsSequence`, `SymbolsCombinationsGenerator`, `SymbolsCombinationsAnalyzer`, and `VideoSlotWithFreeGamesConfig`.
- POKIE generates the 5x4 combination, provides left-to-right ways evaluation including wild substitution, scatter counting, and scatter-to-free-game award lookup.
- The adapter injects the caller-provided random source; it does not rely on POKIE's ambient `Math.random()` defaults.

## Mechanics still implemented by the isolated game adapter

The game-specific orchestration around the POKIE primitives currently handles cascade sequencing/refill, configured Golden Card conversion, Big Joker spread, multiplier display metadata, and the bounded free-spin session state machine. These are adapters around the third-party primitives, not copied from the user's old Super Ace or old game code. Cascade/free-game composition is deliberately kept outside POKIE's feature-chain session because the library documents restrictions on composing those feature types directly.

## Validation

CI installs the pinned POKIE Core package and runs:
- repository catalogue validation;
- all `services/*.test.mjs` tests, including the adapter and ID49 practice tests.

## Safety and scope

- Practice-only: no authoritative JILI paytable, reel strips, symbol weights, or certified math model has been supplied.
- No payout settlement, wallet debit/credit, ledger, live bet, production API, Sharika D1, or real-money operation.
- POKIE's package is not an RGS, wallet, certification authority, or proof of regulatory compliance.
- No old Super Ace code or older game engine is used as the source mechanics.
- No merge to main and no production deployment.
