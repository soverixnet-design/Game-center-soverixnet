# POKIE Core integration — isolated Game ID49 practice engine

## Third-party engine

The isolated practice engine now uses `@fromstan/pokie-core@2.0.10` (ISC license) for:

- 5-reel × 4-row reel-sequence and screen generation;
- weighted symbol strips built from explicitly supplied integer weights;
- left-to-right ways evaluation, including wild substitution;
- scatter-position counting;
- scatter-to-free-game award lookup through POKIE's free-games configuration.

The integration injects the caller-provided random source into POKIE's reel-strip shuffling and screen-stop generator. It does not use POKIE's ambient `Math.random()` defaults.

## Local orchestration retained

The adapter deliberately keeps the existing practice-round response format and the bounded cascade orchestration around the POKIE evaluator. Cascade removal/refill sequencing and the ID49-specific Golden/Joker feature transforms remain integration code. They are not represented as copied JILI server code or as POKIE's own `CascadingSpinResolver`.

## Important limitations

- This is a third-party-engine-backed practice mechanics adapter, **not** JILI's original ID49 server implementation.
- No verified original reel strips, symbol weights, complete paytable, RNG mapping or full feature specification were recovered. Supplied weights and feature configuration remain explicit inputs.
- No monetary payout or RTP is calculated. No wallet, ledger, account balance or external transaction is accessed.
- POKIE Core is a game-math/runtime library, not an RGS, production wallet, compliance platform or RNG certification. Its documentation distinguishes its secure-random building block from independent certification.
- The POKIE dependency is pinned to 2.0.10 and installed only in the isolated GitHub Actions validation job.

## License attribution

This project consumes `@fromstan/pokie-core`, copyright its upstream authors, under the ISC license. The package's own LICENSE file is distributed with the dependency. No POKIE source files are copied into this repository.

Upstream:
- https://github.com/fromstan/pokie-core
- https://www.npmjs.com/package/@fromstan/pokie-core

## Safety boundary

Changes are confined to the separate Game Center repository branch and draft PR. They do not change Sharika, production D1, production wallets, other games, or deployed Workers.
