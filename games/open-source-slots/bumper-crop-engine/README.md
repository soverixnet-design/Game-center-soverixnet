# Bumper Crop cascade engine — isolated prototype

This folder contains only the 5-reel × 3-row cascade/refill primitive and its tests. It is not the complete Bumper Crop game and does not include reel strips, paytable, bonus ladder, artwork, wallet, API, or casino integration.

## Test

```sh
node --test games/open-source-slots/bumper-crop-engine/cascade.test.mjs
```

## Mechanics verified by this prototype

- Winning cells are marked for removal.
- Symbols above removed cells fall down within the same reel.
- Newly exposed symbols are read from the reel strip immediately above the visible window.
- Each reel's strip position moves backward by the number of removed symbols.
- Empty clears leave unaffected reels unchanged.

## Source and attribution

Adapted from the cascade/refill implementation in [Z1000k/open-source-slots — Bumper Crop](https://github.com/Z1000k/open-source-slots/tree/main/bumper-crop).

The upstream repository's game code is MIT licensed, Copyright (c) 2026 ApexSlots (APEXSLOTS). The original repository's root MIT notice must accompany redistributed copied portions. The upstream game mathematics is ported from [slotopol/server](https://github.com/slotopol/server), MIT, copyright schwarzlichtbezirk. No CC BY artwork is included in this isolated prototype.

This prototype is kept separate from the Super Ace ID49 engine. It does not change Sharika, production services, wallets, or existing games.
