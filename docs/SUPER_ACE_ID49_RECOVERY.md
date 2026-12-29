# Super Ace ID49 mechanics recovery — isolated scaffold

Status: NOT an original JILI server implementation.

## Evidence reviewed
- The ID49 client archive is a Cocos Creator 3.8.8 web-mobile capture. Its README says server logic is absent and gameplay is not proven.
- The public JILI Seamless API describes wallet transport (auth, bet, cancelBet). It accepts a provider-computed winloseAmount; it does not publish the provider RNG, reel-stop selection, paytable, or settlement algorithm.
- The public ScatterClone repository is a fan-made client-side recreation. Its README prohibits commercial deployment/distribution. Its main.js uses browser Math.random() and does not implement authoritative server wallet/payout settlement. This branch does not copy its source or assets.

## Additional Firecrawl research — third-party game guides, not a licensed math specification
Pages retrieved:
- https://scattergamesph.com/game/super-ace-jili-scatter-slot/
- https://www.demoslot.com/free-slots/super-ace-jili-games-slot/
- https://jiligames.com/PlusIntro/49?showGame=false (official catalogue entry previously checked; it does not expose the complete payout math or RNG).

The two third-party guides broadly agree on these visible mechanics:
- 5 reels × 4 rows, 1,024 ways; wins use 3+ matching symbols on adjacent reels from the left.
- Golden Cards appear on reels 2–4 and transform into Joker wilds after participating in a winning elimination.
- Little Joker occupies the converted position; Big Joker can spread to up to four positions on reels 2–5, excluding Scatter/Joker according to the ScatterGamesPH guide.
- Base-game combo multiplier ladder is x1, x2, x3, x5; free-game ladder is x2, x4, x6, x10.
- Three or more scatters trigger free games; the ScatterGamesPH guide says 10 free games and +5 on a 3-scatter retrigger.
- DemoSlot's guide lists these five-of-a-kind returns against total bet: Ace 2.5x, King 2x, Queen 1.5x, Jack 1x, Spade/Heart 0.5x, Diamond/Club 0.25x.

Important limitations and conflicts:
- These are operator/affiliate review pages, not JILI's signed math configuration or certified paytable. The listed RTP and maximum-win claims vary across pages and should not be treated as authoritative.
- Exact 3-kind and 4-kind values were not available in the retrieved text. The paytable image OCR was incomplete/ambiguous, so no values were inferred from it.
- The free-spin trigger/retrigger detail is not consistently described across the pages.
- No reel strips, per-reel symbol weights, RNG algorithm/seed contract, bonus-state transition table, or authoritative round settlement implementation was found.
- Therefore these sources are useful for designing a visual/feature test checklist, but NOT sufficient to calculate authentic wins, certify RTP, or connect real wallet balances.

## What this branch adds
services/super-ace-id49-engine.mjs is an independently written mechanics scaffold:
- 5 reels × 4 rows;
- weighted symbol draws with an injected RNG;
- left-to-right 1024-ways-style symbol counting;
- wild substitution;
- cascade removal/refill;\n- configurable base/free cascade multiplier ladders (third-party guide values can be supplied as configuration; they are not hardcoded as certified JILI math);
- 3+ scatter free-spin trigger (award count configurable);
- no wallet access and no payout claim.

## Required before playable settlement
1. Obtain a verified, licensed paytable and exact symbol weights / reel strips / special-symbol rules.
2. Confirm cascade multiplier, Golden Card conversion, Big/Little Joker behavior, free-game multiplier and retrigger rules against an authorized specification.
3. Verify Golden Card conversion timing, Joker placement/spread rules, multiplier reset/cap behavior, and free-game retrigger rules against an authorized specification; current code does not yet implement Golden Card/Joker transitions.\n4. Add independent golden test vectors from an authorized reference implementation.
4. Add an isolated free-practice settlement adapter and idempotent round storage.
5. Only after staging tests and explicit approval, consider a wallet adapter. This branch does not touch Sharika D1 or production.

The engine deliberately returns NOT_CALCULATED_PAYTABLE_REQUIRED. Do not expose it as an authentic JILI game or connect it to a wallet until the missing rules are verified.

## Additional ScatterClone source audit (main.js)
The client code was inspected directly. It is not a safe source of production probability or payout rules:
- Initial draw is Math.floor(Math.random() * 520) + 1, so the only possible values are 1–520.
- The switch cases for values 521 and 522 (Wild and Red Wild) are therefore unreachable during initial spins.
- The mapping repeats the condition random == 64 where the Golden Heart case appears intended; the Golden Heart symbol is not assigned by that mapping.
- Scatter is mapped to values 513–520 (8 of 520 outcomes in this clone's initial draw).
- Golden variants appear as isolated single values in the ranges; the clone's mapping is not an official JILI reel strip or verified probability table.
- The code uses DOM image equality and Math.random(), and contains client-side state only. It does not expose a server RNG, round signature, authoritative paytable, or wallet settlement.
- Golden-card conversion and Red Wild placement are implemented as visual/client-side mutations, not as a trusted settlement contract.

These findings are reasons NOT to transplant the clone's random mapping. The independent engine accepts an injected secure RNG and configurable symbol weights; the actual weights, reel strips, payout table, Golden Card/Red Wild transformations, and free-game multiplier still require a licensed specification or authorized golden test vectors.
