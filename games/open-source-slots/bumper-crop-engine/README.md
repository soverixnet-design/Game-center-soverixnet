# Bumper Crop isolated practice demo

Standalone browser demo using the openly licensed Bumper Crop game engine and reel data from [Z1000k/open-source-slots](https://github.com/Z1000k/open-source-slots/tree/main/bumper-crop).

## Run locally
```bash
npm install
npm run dev
```
Build with `npm run build`; engine checks with `npm test`.

## Included
- 5x3 field, 25 fixed paylines, 12 symbols and upstream 95.548865% reference reel set.
- Scarecrow wild, tractor scatter, pay evaluation, cascade/refill.
- Five-floor Barn Ladder with golden prize/multiplier and bucket stop.
- Mobile-responsive standalone interface and local practice credits.

## Boundaries
This is a practice demo only, not a production gambling service or certified random game server. The browser uses a demo PRNG and in-memory credits. No account, casino API, payment, real-money wallet, Sharika or production integration is present. The published RTP is the upstream project's reference figure, not a new independent certification.

Game code is MIT. The game math and reel strips are ported from slotopol/server (MIT). License texts are preserved in this folder. No third-party artwork is bundled.
Upstream: https://github.com/Z1000k/open-source-slots/tree/main/bumper-crop
