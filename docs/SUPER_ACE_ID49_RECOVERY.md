# Super Ace ID49 mechanics recovery — isolated scaffold

Status: NOT an original JILI server implementation.

## Evidence reviewed
- The ID49 client archive is a Cocos Creator 3.8.8 web-mobile capture. Its README says server logic is absent and gameplay is not proven.
- The public JILI Seamless API describes wallet transport (auth, bet, cancelBet). It accepts a provider-computed winloseAmount; it does not publish the provider RNG, reel-stop selection, paytable, or settlement algorithm.
- The public ScatterClone repository is a fan-made client-side recreation. Its README prohibits commercial deployment/distribution. Its main.js uses browser Math.random() and does not implement authoritative server wallet/payout settlement. This branch does not copy its source or assets.

## What this branch adds
services/super-ace-id49-engine.mjs is an independently written mechanics scaffold:
- 5 reels × 4 rows;
- weighted symbol draws with an injected RNG;
- left-to-right 1024-ways-style symbol counting;
- wild substitution;
- cascade removal/refill;
- 3+ scatter free-spin trigger (award count configurable);
- no wallet access and no payout claim.

## Required before playable settlement
1. Obtain a verified, licensed paytable and exact symbol weights / reel strips / special-symbol rules.
2. Confirm cascade multiplier, Golden Card conversion, Red Wild behavior, free-game multiplier and retrigger rules against an authorized specification.
3. Add independent golden test vectors from an authorized reference implementation.
4. Add an isolated free-practice settlement adapter and idempotent round storage.
5. Only after staging tests and explicit approval, consider a wallet adapter. This branch does not touch Sharika D1 or production.

The engine deliberately returns NOT_CALCULATED_PAYTABLE_REQUIRED. Do not expose it as an authentic JILI game or connect it to a wallet until the missing rules are verified.
