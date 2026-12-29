# POKIE-inspired primitive integration — ID49 isolated branch

Implemented on 2026-12-29 in `super-ace-id49-engine-20261229`.

## What changed

The practice engine now delegates three generic mechanics primitives to a separate dependency-free module:

- `drawWeightedSymbol`: weighted discrete symbol sampling with an injected random source; it does not call ambient `Math.random()`.
- `evaluateLeftToRightWays`: left-to-right consecutive-reel ways evaluation, including configured Wild, Little Joker, Big Joker and Golden Card base-symbol substitution.
- `resolveCascades`: deterministic evaluate/apply sequencing with a hard maximum-step guard.

The ID49-specific module still owns its configurable Golden Card conversion, Big Joker spread, refill, free-spin/retrigger session state, and output contract. The helper module is inspired by the public architecture described by POKIE but is independently implemented; no POKIE source code or assets are copied and no runtime dependency is installed.

## Validation added

- `services/slot-engine-primitives.test.mjs` covers weighted draws, ways counting, left-to-right stopping, deterministic cascade sequencing and max-step protection.
- CI now runs all `services/*.test.mjs` tests, in addition to the repository catalogue validation.
- Existing ID49 tests remain in place.

## Still intentionally disabled

- No authoritative paytable or payout calculation.
- No provider reel strips, exact symbol weights, certified RNG, or original JILI remote game bundle.
- No wallet, balance, ledger, live bet, production API, or Sharika D1 integration.
- No merge to main and no production deployment.

This is a more modular, testable practice engine, not a recovered or certified JILI ID49 server.
