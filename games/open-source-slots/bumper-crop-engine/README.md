# Bumper Crop isolated practice demo

Standalone browser practice demo based on the openly licensed [Bumper Crop project](https://github.com/Z1000k/open-source-slots/tree/main/bumper-crop) and its published slot math.

## Run locally

```bash
npm install
npm run dev
```

Build with `npm run build`; automated checks with `npm test`.

## Included

- 5x3 field, 25 fixed paylines, 12 symbols and the upstream project's 95.548865% reference reel-set label.
- Scarecrow wild, tractor scatter, pay evaluation, cascade/refill.
- Five-floor Barn Ladder with prizes, multiplier steps and bucket stop.
- Mobile-responsive standalone interface and local practice credits.

## Accuracy and limitations

This is a practice demo, not a production gambling service or certified random game server. The browser uses a demo PRNG and in-memory credits. No account, casino API, payment, real-money wallet, Sharika or production integration is present.

The RTP number is a reference figure published by the upstream project; it is not independently certified for this adapted browser build. In particular, the bonus ladder implementation documents an interpretation of the upstream reference behavior in `src/engine/bonus.ts`; do not present this demo as an independently verified mathematical reproduction or use its figure for regulated play.

## Licensing and attribution

- `LICENSE`: upstream game code MIT, Copyright (c) 2026 ApexSlots (APEXSLOTS).
- `slotopol-LICENSE`: reference reel math and paytable source MIT, Copyright (c) schwarzlichtbezirk, 2023-2026.
- `LICENSE-ART.md`: upstream artwork is CC BY 4.0 and requires attribution to APEXSLOTS. This isolated demo bundles no third-party artwork.

The reel strips, paytable and game math are adapted from [slotopol/server](https://github.com/slotopol/server), `game/slot/novomatic/cashfarm`. The user interface in this isolated demo is independently authored. Preserve all three notices if redistributing the applicable material.
