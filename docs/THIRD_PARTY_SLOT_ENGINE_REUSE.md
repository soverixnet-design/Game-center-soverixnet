# Third-party slot-engine reference and reuse plan

Status: POKIE Core is integrated into the isolated Super Ace ID49 practice branch. This does not claim to reproduce JILI's proprietary engine.

## Selected reusable reference: POKIE

- Project: https://github.com/fromstan/pokie-core
- License: ISC (confirmed by the project's public README).
- Purpose: server-side JavaScript/TypeScript video-slot game-logic framework.
- Relevant documented capabilities:
  - ways, scatter, cluster and line evaluators;
  - reel strips and symbol-combination generation;
  - deterministic cascade resolver with a maximum-step guard;
  - free-games session types;
  - simulation, RTP/hit-frequency/volatility reporting;
  - serialization of session results for a game client.
- Documentation: https://github.com/fromstan/pokie-core/tree/master/docs

## What to adapt for ID49

1. Keep outcome generation, evaluation, cascade resolution, free-game state, and presentation events as separate modules.
2. Use reel-strip sampling and explicit per-reel symbol configuration once a licensed/verified ID49 math sheet is available.
3. Keep ways evaluation left-to-right and expose per-symbol win breakdowns.
4. Make cascade resolution deterministic from a supplied outcome stream and enforce a hard maximum-step guard.
5. Model free games as an explicit isolated session state machine, including retriggers and POKIE's scatter-award configuration. POKIE's authored feature-chain API does not compose free games with cascade feature chains, so the integration uses its low-level cascade resolver.
6. Add deterministic seeded replay for tests and round audit, while keeping production entropy separate.
7. Add aggregate simulations for hit rate/RTP/volatility only after the complete paytable and symbol weights are verified.

## Security and correctness constraints

- Do not use POKIE's default Math.random()-based RNG for authoritative outcomes. Its documentation identifies that default as non-cryptographic. The current adapter injects randomInt into reel-strip generation, reel stops and feature refills; retain a cryptographically secure provider for any future server-side authoritative runtime.
- A secure RNG primitive alone is not certification. Any regulated or real-money use requires independent RNG certification and jurisdictional compliance review.
- POKIE is a game-logic library, not an RGS, wallet, ledger, or certification authority.
- Do not connect this framework to Sharika D1, production wallets, live provider endpoints, or real-money settlement.
- Do not copy third-party source code or assets unless the exact license and attribution requirements have been reviewed. This note records the ISC project as a candidate dependency/reference; it does not copy POKIE source files.

## ID49-specific gaps that remain

POKIE Core supplies the actual reel generator, ways evaluator, and bounded cascade resolver used by the adapter, not JILI's proprietary Super Ace math. The following still require an authorized provider specification, licensed math sheet, or verified golden test vectors:

- exact reel strips and per-reel symbol weights;
- complete 3/4/5-kind paytable and aggregation policy;
- authoritative Golden Card conversion timing;
- Big Joker trigger, copy count, eligible reels, and target-selection behavior;
- Little Joker interactions and special-symbol precedence;
- cascade/free-game multiplier reset and cap rules;
- exact free-game trigger/retrigger rules;
- provider RNG contract and round settlement rules.

Until those are verified, the existing engine remains practice-only and must continue returning NOT_CALCULATED_PAYTABLE_REQUIRED with wallet untouched.
