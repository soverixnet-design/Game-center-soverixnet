# Super Ace ID49 mechanics recovery — isolated scaffold

Status: this is NOT an original JILI server implementation and is not ready for real-money or wallet settlement.

## Evidence reviewed

- The ID49 client archive is a Cocos Creator 3.8.8 web-mobile capture. Its README says server logic is absent and gameplay is not proven.
- The public JILI Seamless API describes wallet transport (auth, bet, cancelBet). It accepts a provider-computed `winloseAmount`; it does not publish provider RNG, reel-stop selection, paytable, or settlement logic.
- The public ScatterClone repository is a fan-made client-side recreation. Its README prohibits commercial deployment/distribution. Its code uses browser `Math.random()` and does not implement authoritative server wallet/payout settlement. This branch does not copy its source or assets.

## Additional research — third-party game guides, not an authorized math specification

Pages reviewed:
- https://scattergamesph.com/game/super-ace-jili-scatter-slot/
- https://www.demoslot.com/free-slots/super-ace-jili-games-slot/
- https://jiligames.com/PlusIntro/49?showGame=false

The third-party guides broadly describe these visible mechanics:
- 5 reels × 4 rows and 1,024 ways; wins use 3+ matching symbols on adjacent reels from the left.
- Golden Cards appear on reels 2–4 and transform into Joker wilds after participating in a winning elimination.
- Little Joker occupies the converted position; Big Joker can spread to up to four positions on reels 2–5, according to one guide.
- A base-game combo multiplier ladder of x1, x2, x3, x5 and a free-game ladder of x2, x4, x6, x10.
- Three or more scatters trigger free games; one guide says 10 free games and +5 on a 3-scatter retrigger.
- One guide lists five-of-a-kind returns against total bet: Ace 2.5x, King 2x, Queen 1.5x, Jack 1x, Spade/Heart 0.5x, Diamond/Club 0.25x.

These claims are unverified third-party descriptions. They are useful as a feature checklist only, not as certified JILI math.

## Important missing information

- Exact 3-kind and 4-kind payout values were not available in the retrieved text. The paytable image OCR was incomplete/ambiguous, so no values were inferred.
- Free-spin trigger and retrigger details are not consistently described.
- No official reel strips, per-reel symbol weights, RNG algorithm/seed contract, bonus-state transition table, or authoritative round settlement implementation was found.
- RTP and maximum-win claims vary across third-party pages and are not treated as authoritative.

## What this branch implements

`services/super-ace-id49-engine.mjs` is an independently written practice mechanics scaffold:
- 5 reels × 4 rows;
- weighted symbol draws with an injected RNG;
- left-to-right ways-style symbol counting;
- wild substitution;
- cascade removal/refill;
- configurable base/free cascade multiplier ladders (third-party values are not hardcoded as certified JILI math);
- configurable 3+ scatter free-spin award;
- configurable Little Joker behavior: its configured symbol substitutes as Wild only at its own cell and does not spread;
- configurable Big Joker practice behavior: the caller must explicitly provide the Big Joker symbol, exact copy count, and eligible zero-based reel indexes; a triggered winning Big Joker selects targets without replacement and converts them to ordinary wilds;
- a session state machine that plays awarded Free Games, applies +5 retriggers, tracks remaining/free spins played, and enforces a configurable safety cap;
- no wallet access and no payout calculation.

The current code now supports a configurable Golden Card-to-wild transition: configure `goldenSymbols` as a map from each golden symbol to its paying base symbol. When that golden symbol participates in a winning left-to-right combination, its cleared position is retained as the configured wild for the next cascade. Tests cover conversion after a win and retention when no win occurs. This is an independently configurable practice mechanic based on public descriptions, not a verified reproduction of JILI's internal implementation. Big Joker spread is now represented by an explicit configurable practice rule. Public guides do not establish the authentic copy count or target-selection algorithm, so the code has no guessed defaults: the caller must supply both. This is not verified JILI server behavior. The practice free-game session state machine is now implemented and tested for base-game awards, Free Game play, retriggers, and safety-cap tracking. A provider-certified payout table and payout calculation remain disabled; only secondary-source reference factors are stored.

## Required before any authentic settlement

1. Obtain a verified, licensed paytable and exact symbol weights/reel strips/special-symbol rules.
2. Confirm cascade multiplier, Golden Card conversion, Big/Little Joker behavior, free-game multiplier, and retrigger rules against an authorized specification.
3. Verify Golden Card conversion timing, Joker placement/spread, multiplier reset/cap, and free-game retrigger behavior.
4. Verify Big Joker copy count, eligible reels, target selection, timing, and interaction with Little Joker against an authorized reference; current configurable spread is only a practice simulation.
5. Build and test an isolated practice settlement adapter with idempotent round storage; keep it disconnected from real wallets.
6. Only after staging tests and explicit approval, consider a wallet adapter. This branch must not touch Sharika D1 or production.

The engine deliberately returns `NOT_CALCULATED_PAYTABLE_REQUIRED`. Do not present it as an authentic JILI game or connect it to a wallet until the missing rules are verified.

## ScatterClone source audit

The client code was inspected as a mechanics reference, not copied:
- Initial draw is `Math.floor(Math.random() * 520) + 1`, so only values 1–520 are possible.
- Switch cases for values 521 and 522 (Wild and Red Wild) are unreachable during initial spins.
- The mapping repeats `random == 64` where the Golden Heart case appears intended; Golden Heart is not assigned by that mapping.
- Scatter maps to values 513–520 (8 of 520 outcomes in this clone's initial draw).
- Golden variants appear as isolated values; this is not an official reel strip or verified probability table.
- The code uses DOM image equality and `Math.random()`, and contains client-side state only. It does not expose a server RNG, signed round, authoritative paytable, or wallet settlement.

These findings are why the clone's random mapping is not transplanted. Actual weights, reel strips, payout table, Golden Card/Joker transformations, and free-game rules still require an authorized specification or golden test vectors.


## Online-Gambling Super Ace rules reference (review page, not JILI specification)

Source reviewed live on 2026-12-29:
- https://www.online-gambling.com/philippines/slots/super-ace/
- The page labels itself an independent review and says its 97% RTP figure is not published by JILI. Its details are treated as secondary observations, not provider-certified math.

The page describes:
- Golden Cards on reels 2, 3, and 4 (zero-based indexes 1, 2, 3); a Golden Card participating in a win flips into a Joker for the next cascade.
- Base cascade multipliers x1, x2, x3, x5; Free Games x2, x4, x6, x10.
- Three or more scatters award 10 Free Games; three or more scatters during Free Games retrigger +5.
- Big Joker converts up to four positions to Wild; Little Joker makes only its own position Wild.
- The page lists five-of-a-kind examples only: Ace 2.5x, King 2x, Queen 1.5x, Jack 1x, Spades/Hearts 0.5x, Diamonds/Clubs 0.25x, before combo multiplier.

This branch now adds configurable rule support for Golden Card reel eligibility, Free Game retrigger award, and a Big Joker copy-count ceiling of four. Little Joker is now represented as a local Wild substitute with no copied positions. The exact Big Joker count/target selection remains configurable and unverified. The code now stores a complete published 3/4/5-kind paytable reference for all eight regular symbols, based on CasinoPlus's guide and corroborating JILI bet-setting notes. It remains reference-only, not provider-certified; the engine still does not calculate payouts. Official reel strips, per-reel weights, and provider RNG remain unavailable.

The above rules are a mechanics reference only. They are not copied code and do not establish that this independent practice engine is identical to JILI's original implementation.
