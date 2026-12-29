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
- One guide lists five-of-a-kind examples, but no complete, authoritative paytable was recovered; no 3-kind or 4-kind values are assumed.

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

The current code now supports a configurable Golden Card-to-wild transition: configure `goldenSymbols` as a map from each golden symbol to its paying base symbol. When that golden symbol participates in a winning left-to-right combination, its cleared position is retained as the configured wild for the next cascade. Tests cover conversion after a win and retention when no win occurs. This is an independently configurable practice mechanic based on public descriptions, not a verified reproduction of JILI's internal implementation. Big Joker spread is now represented by an explicit configurable practice rule. Public guides do not establish the authentic copy count or target-selection algorithm, so the code has no guessed defaults: the caller must supply both. This is not verified JILI server behavior. The practice free-game session state machine is now implemented and tested for base-game awards, Free Game play, retriggers, and safety-cap tracking. A provider-certified payout table and payout calculation remain disabled; no payout factors are stored.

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

This branch now adds configurable rule support for Golden Card reel eligibility, Free Game retrigger award, and a Big Joker copy-count ceiling of four. Little Joker is now represented as a local Wild substitute with no copied positions. The exact Big Joker count/target selection remains configurable and unverified. No complete, independently verified 3/4/5-kind paytable was established from the accessible source material. Earlier candidate values were removed rather than treated as verified. The engine does not calculate payouts. Official reel strips, per-reel weights, and provider RNG remain unavailable.

The above rules are a mechanics reference only. They are not copied code and do not establish that this independent practice engine is identical to JILI's original implementation.


## Official ID49 client bootstrap inspection — 2026-12-29

The official public JILI launch page exposes a Cocos Creator 3.8.8 client at:
- `https://casino-wbgame.jiligames.com/fullhouse/`

The public Cocos scene pack at:
- `/fullhouse/assets/main/import/07/07659ce1f.80bfd.json`

contains a serialized game launcher component with these explicit fields:
- `gameID: "49"`
- `serverPath: "fullhouse"`
- `gameBundleName: "game"`
- `gamePrefabPath: "MainGame"`
- `serverType: "Slot"`
- `hardNums: 2`

The main bundle manifest is publicly readable at:
- `/fullhouse/assets/main/config.16e8b.json`

It lists the main scene and UI assets, but it does not include the actual `game` remote bundle's gameplay source or server math. The public bootstrap JavaScript reads `LobbyData.cdnHost` at runtime and constructs a versioned remote URL for the `aeon` bundle. When no lobby host is supplied, the client code falls back to `https://test-wbgame.jlfafafa1.com/aeond/3.8/web-mobile`.

A direct read of that fallback's `assets/versions.json` returned HTTP 403 from the research fetch. This is an access restriction, not evidence that the bundle does not exist. No attempt was made to bypass it, reuse session credentials, or probe protected endpoints.

### Consequence

We have verified the official launcher metadata and the remote-bundle loading architecture. We have **not** recovered the actual remote `game` bundle, its gameplay scripts, provider RNG, reel strips, paytable, or settlement service. The isolated practice engine remains separate and cannot be described as the original JILI game. The next legitimate integration prerequisite is an authorized staging bundle/endpoint or provider-supplied test access and specification. Do not point the practice engine at the live provider service, and do not add wallet or production connectivity.


## Cloudflare staging inventory inspection — 2026-12-29

Read-only inspection of the existing Cloudflare staging Workers found:

- `sentosa-games-api-staging.soverixnet.workers.dev` is a 38-entry catalogue/admin API backed by the separate `sentosa-games-core-staging` D1 database. Its routes expose catalogue reads, game metadata reads, iframe demo launch via stored `demo_url`, and admin-only preview/staging/disabled catalogue status changes. It does not expose a Super Ace ID49 game engine, provider RNG, ID49 session/round generation, or ID49 settlement route.
- A read-only query of its `games` table returned 38 entries. No `super-ace`, `fullhouse`, or JILI ID49 entry exists. All listed entries were in `preview` status.
- `soverix-games-provider-staging.soverixnet.workers.dev` is a separate B2B game-licensing/customer-order service bound to `soverix-games-licensing-staging` D1. It is not the game runtime or ID49 provider engine.
- `soverix-assets-provider-staging` is a separate digital-assets licensing service. It is not the ID49 remote game bundle host.
- The Sentosa staging D1 contains wallet and hosted-game tables for other projects, but no ID49 integration was found. No writes, migrations, wallet actions, catalogue edits, or deployment changes were made.

### Result

There is no verified existing isolated ID49 staging runtime to attach the recovered mechanics to. The catalogue-only Sentosa API and B2B licensing Worker were deliberately left unchanged. A new isolated practice-only Worker could be created from the independent simulator, but it would not be the original JILI client or server logic and must remain clearly labelled as a practice simulation with no wallet or payout settlement.


## Additional recovered Cloudflare resources — 2026-12-29

A full read-only inventory of the connected Cloudflare account found older Super Ace-related staging resources that were not in the first ID49 scan:

### `streamplay-super-ace-ledger-test-api`
- Deployed Worker with a bound D1 database named `streamplay-ledger-test`.
- Source contains an isolated Super Ace-style practice spin route, injected cryptographic random draw, server-side symbol evaluation, virtual-credit debit/credit, round settlement/recovery, and authenticated player wallet routes.
- Its internal game identifier is `SPG-025`, rules label in source is `super-ace-server-practice-v1`.
- This is a previous independent practice implementation, NOT the original JILI ID49 server. Its source has a simplified symbol/weight/payout model, does not implement the full verified Golden Joker/Big Joker/Free Games rules, and must not be treated as certified JILI math.
- Its D1 currently contains 9 players, 9 wallets, 15 rounds, 9 actions and 21 ledger entries across multiple test game IDs. This confirms it was used for prior testing, not that it holds original JILI provider results.

### `sbg2` and `jili-game-wallet-staging`
- A separate Worker named `sbg2` is bound to D1 `jili-game-wallet-staging`.
- It exposes an HMAC-protected demo wallet event endpoint with bet/win/adjustment ledger rows.
- Database currently has 0 wallet users and 0 ledger rows.
- This is a wallet adapter only; no game client, RNG, reel strips, paytable or ID49 engine was found in it.

### R2 assets
- Bucket `streamplay-assets-recovered` contains 46 objects under `recovered-v2/slots/super_ace/`: game logo, card and Golden Card artwork, Big/Little Joker, Scatter, controls, intro artwork and 11 audio files.
- Object metadata points many of these asset copies to `https://livestreamgames.sheikhit.net/slots/super_ace/`; this establishes an asset-source trail, not proof that these files are the original JILI client bundle or that all rights/versions match.
- No JavaScript/TypeScript game runtime, Cocos bundle manifest, reel-strip data, authoritative RNG weights, or server math file exists under that Super Ace R2 prefix.
- The separate `recovered-v2/deep-assets/slots/super_ace/thumb-super-ace.png` is a catalogue thumbnail only.

### Recovery conclusion
The user's Cloudflare account does contain prior Super Ace practice server code, a separate empty JILI wallet staging adapter, and a partial Super Ace asset collection. None of these is the official JILI ID49 remote game bundle or original provider server logic. Preserve all three as evidence; do not overwrite, repurpose, or deploy them. Continue looking for the missing original client bundle/config and any older source archive in the connected private repositories/backups.


## Full Super Ace website snapshot recovered from R2 — 2026-12-29

A further read-only search of all connected R2 buckets found the full stored HTML source object:

- Bucket: `streamplay-assets-recovered`
- Object: `recovered-v2/deep-source/super-ace_game_1`
- Size: 162,992 bytes; 4,168 lines; served/stored as `text/html; charset=utf-8`.
- It contains the complete responsive Super Ace game-page UI, 5 reel-column DOM, animation sequence, paytable/help modal, spin history/leaderboard UI, audio references, and response-driven cascade/free-spin presentation.
- It does not contain the authoritative spin engine. The client calls server routes and expects the server to return `initial_grid`, `cascades`, `scatter_positions`, `free_spins_sequence`, `win_amount`, and `new_balance`.
- Embedded API route references are `/super-ace/api/spin`, `/super-ace/api/buy-bonus`, `/super-ace/api/leaderboard`, and a user-history route. The source contains a dynamic CSRF token and a source-key field; those values are deliberately not copied into recovery notes or reused.
- The public host root currently redirects to `/play` and returns HTTP 200 with a lobby listing Super Ace and many other games. The previously embedded game-page path `/super-ace` currently returns HTTP 404. Firecrawl map of the host only discovered the lobby/root; no public backend source route was discovered.
- The HTML explains expected client-side response fields and presentation behavior, but does not prove or disclose the server's RNG, reel strips, authoritative paytable, Big Joker target algorithm, or settlement implementation.

### Cross-account repository check
- The connected Yfast GitHub account has `yfastvpn/super-ace-game-1`, which contains two ID49 archive parts and a separate ID439 Scratch archive. Its commit history contains only archive uploads and the archive-inspection workflow; no original backend source files were present.
- `yfastvpn/jili-games-recovery-private` contains only a minimal README.
- Searches across the connected Yfast repositories for the old API host and endpoint names returned no source matches.

### Updated recovery assessment
The best recovered website artifact is now the complete 162,992-byte HTML client snapshot plus 46 Super Ace artwork/audio objects in R2. The missing part is the old server behind the embedded API routes. The existing Cloudflare Super Ace practice Worker is not that backend. No external API action, spin, bet, bonus purchase, wallet debit, or production change was made.


## Bounded simulation and round audit — 2026-12-29

The isolated practice engine now returns a copy of each round's initial 5×4 grid and exposes `runSuperAcePracticeSimulation` for bounded distribution diagnostics (1–100,000 rounds). The report aggregates initial symbol counts, scatter-count frequencies, cascade-count frequencies, Free Game trigger frequency, and maximum-cascade-cap hits.

The simulator deliberately omits payout totals, RTP, expected value, and win-rate claims because the authoritative ID49 paytable, reel strips, and provider symbol weights are still unavailable. It uses only the caller-injected random source; it does not call `Math.random`, connect to a provider, or touch any wallet. Its output is a diagnostic of the supplied practice configuration, not a model of JILI's certified game mathematics.


Each practice round now carries `auditVersion: 1`, the original 5×4 grid, and a per-cascade before/after grid snapshot with the evaluated wins, removed positions, Golden Card conversions, Big Joker trigger decision, and resulting spread positions. These snapshots support deterministic test inspection and debugging; they are not provider-signed records or proof of fairness.
