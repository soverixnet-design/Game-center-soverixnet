# JILI game 731 — partial public client asset recovery

Date: 2026-12-26

## Scope
Catalogue ID: 731  
Title: Plinko Football  
Engine: Cocos Creator 3.8.8

## Existing source files preserved
- `assets/game/config.a8fda.json` — game manifest (584 UUID entries).
- `assets/game/index.a8fda.js` — game bundle loader.
- `assets/game/game.a8fda.zip` — original binary game bundle archive (279,410 bytes).
- `assets/game/import/09/09642f7c3.7ae65.json` — large public import JSON resource.
- `cocos-js/cc.25ce2.js` — Cocos engine runtime.
- `cocos-js/assets/spine-CC34fKUR.wasm` — Spine WASM runtime.
- Existing initial-load public source capture under `firecrawl-network/plinkofootball/`.

## Original ZIP inventory
The original ZIP contains 30 entries: 5 import binary packs and 25 native binary/ASTC resources. Together with the large JSON import resource, all 6 game manifest import-pack entries are accounted for. The ZIP inventory is preserved at `GAME-ZIP-ENTRY-INVENTORY.json`.

## Native manifest audit — 2026-12-26
- 274 unique native manifest references enumerated.
- 2,080 type-specific public candidate URLs probed.
- 222 unique native assets returned HTTP 200 and were downloaded.
- 10,068,760 source bytes downloaded; 0 download failures.
- Per-file SHA-256 values recorded in `firecrawl-network/NATIVE-222-SHA256-MANIFEST-2026-12-26.json`.
- Full mapping: `firecrawl-network/NATIVE-274-REFERENCE-MAPPING-2026-12-26.json`.
- 52 references remain unresolved under the tested extension matrix; additional formats or sources may still exist.

## Native archive
- ZIP size: 5,164,022 bytes.
- ZIP SHA-256: `6d860e9aed75689fc3aed39b0cb6f179016dff60407460cf6c2becc67f39fbc0`.
- Base64 split into 9 parts under `binaries/jili-731-native-assets-2026-12-26.zip.b64.part001` through `part009`.
- Reassemble by concatenating parts in numeric order, Base64-decoding the combined text, then extracting the ZIP.
- Archive metadata: `binaries/NATIVE-ARCHIVE-MANIFEST-2026-12-26.json`.

## Status and limitations
This is a substantial partial public-client recovery, not a complete standalone game package. The 52 unresolved native references, complete bundle dependency audit, authorized launch integration, and independent gameplay test remain outstanding. No authenticated provider launch, gameplay action, bet, wager, or purchase was performed. 


## Follow-up candidates — 2026-12-26

Four additional public asset URLs have been reported as located, but the binary bodies have not yet been downloaded, signature-checked, SHA-256 verified, or committed:
- `11cbea4fe.c2852.webp` (note: the current 274-reference mapping records this UUID/version with a `.png` extension; confirm the exact live response before saving or changing the manifest).
- `1205f7aee.c9499.astc`.
- `1a2449d44.590e5.astc`.
- `1dfe9860c.df534.astc`.

These four candidates are **not included** in the 224/274 recovered count. The current mapping remains 224 resolved / 50 unresolved until each exact URL response is archived and validated. Gameplay remains unverified.
