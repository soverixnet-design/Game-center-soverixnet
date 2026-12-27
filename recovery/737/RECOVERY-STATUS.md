# JILI Game 737 — partial public client recovery

Checked: 2026-12-26  
Catalogue title: Jackpot Football  
Catalogue ID: 737  
Trial page: `https://jiligames.com/PlusTrial/737/en-US`

## Preserved files

- `recovery/737/assets/main/config.9dcb0.json` — HTTP 200; main bundle manifest; 20 UUID entries; one import pack.
- `recovery/737/assets/main/import/01/01136d8b1.2aef7.json` — HTTP 200; main import pack; 9,080 bytes.
- `recovery/737/assets/internal/config.58359.json` — HTTP 200; internal manifest; 19 UUID entries; one import pack.

## Publicly observed client resources

All listed resources returned HTTP 200 during the public trial-page inspection. Sizes are captured response-body lengths.

| Resource | Bytes |
|---|---:|
| `style.02f4a.css` | 1,222 |
| `src/system.bundle.543e6.js` | 12,259 |
| `src/import-map.5f72e.json` | 46 |
| `index.dc053.js` | 2,159 |
| `application.4b736.js` | 11,104 |
| `cocos-js/cc.25ce2.js` | 1,592,005 |
| `src/settings.3e694.json` | 21,404 |
| `cocos-js/spine-BGFFnNyc.js` | 119 |
| `cocos-js/spine.wasm-CwfEpiCe.js` | 21,782 |
| `cocos-js/assets/spine-CC34fKUR.wasm` | 273,568 (base64 response representation) |
| `src/chunks/bundle.18d0b.js` | 110,915 |
| `assets/internal/index.58359.js` | 7,773 |
| `assets/internal/config.58359.json` | 1,932 |
| `assets/internal/import/0c/0ca60d3e4.828c7.json` | 158,889 |
| `src/aeon-framework/scripts/utils/fflate.min.5fd4f.js` | 33,382 |
| `assets/main/config.9dcb0.json` | 1,113 |
| `assets/main/index.9dcb0.js` | 476,211 |
| `assets/main/import/01/01136d8b1.2aef7.json` | 9,080 |
| `assets/main/native/f6/f682feac-5c28-477b-8a10-03cce06eebba.47bbc.webp` | 92 |

## Completeness

- Cocos runtime and client bootstrap scripts were publicly served.
- Main manifest and its single declared import pack were preserved.
- Internal manifest and its single import pack are preserved in the repository.
- Native asset references remain incomplete.
- The game-specific `game` bundle is partially recovered: manifest, loader, 44 of 45 declared standalone import packs, and a ZIP archive containing 5 import binary packs plus 13 native files.
- No independent gameplay test has been performed; this is **not** a complete or playable package.

Transient SSO query strings were intentionally not stored or reused. No authentication or access controls were bypassed.

## Additional files preserved in the next pass

- `assets/main/index.9dcb0.js` — 476,211 bytes.
- `src/settings.3e694.json` — 21,404 bytes.
- `src/chunks/bundle.18d0b.js` — 110,915 bytes.
- `assets/internal/index.58359.js` — 7,773 bytes.
- `assets/internal/import/0c/0ca60d3e4.828c7.json` — 158,889 bytes.
- `assets/main/native/f6/f682feac-5c28-477b-8a10-03cce06eebba.47bbc.webp` — 92 bytes (captured response representation; verify actual binary decoding before runtime use).

These are preserved client resources, not proof of a complete game package. The full native asset set, launch configuration and an end-to-end gameplay test remain outstanding.

## Game bundle resources preserved — 2026-12-26

The public Cocos `game` bundle manifest `assets/game/config.2f8ed.json` was accessible (HTTP 200) and declares 820 UUID entries. The game loader `assets/game/index.2f8ed.js` and 44 of 45 declared game import packs were preserved as standalone JSON files. One declared pack (`095e6da4e.68034.json`) returned HTTP 404 as a standalone endpoint. The manifest lists 345 native versions; 2 native resources had previously been captured as base64 text and require decoding/verification.

## ZIP extraction completed and verified — 2026-12-26

GitHub Actions run `51951669254` completed successfully. The extraction step and commit step both passed.

- Archive: `recovery/737/assets/game/game.2f8ed.zip` (95,206 bytes).
- Entries extracted: **18 of 18**.
- Total extracted bytes: **363,465**.
- ZIP entry sizes were checked against the inventory before writing.
- SHA-256 checksums were generated for every extracted file and saved in `GAME-ZIP-ENTRY-INVENTORY.json`.
- Extracted files are committed under `recovery/737/extracted/`.
- The 18 entries comprise 5 import binary packs and 13 native `.bin`/`.plist` files.
- The import payload `095e6da4e.68034.bin` is present inside the ZIP even though its standalone JSON URL returned 404.

This extraction verifies the archive contents and byte sizes, not the correctness of decoding every Cocos asset or the ability to launch/play the game. The manifest references 345 native versions; the 13 native ZIP entries are only a subset. Full native-resource reconciliation and an end-to-end gameplay test remain outstanding.

## Native asset recovery follow-up

- Generated `NATIVE-ASSET-INVENTORY.json` directly from the recovered Cocos game manifest: 345 native asset references, all 345 UUIDs unique.
- The inventory records each UUID, version hash, resource path and Cocos resource type. File extensions are deliberately left unresolved until confirmed from the bundle runtime mapping or a successful public fetch; no guessed binary files are presented as recovered.
- Additional native asset fetching was blocked in the prior run because the connected Firecrawl account returned an insufficient-credits response. No claim is made that all 345 native assets are recovered.


## Consolidated public client recovery bundle — 2026-12-27

- Package build workflow: Extract JILI 737 game ZIP run #6 (52142779925) — success.
- Consolidated package workflow: Assemble JILI 737 public client recovery bundle run #4 (52142779979) — success.
- Download artifact: jili-737-public-client-recovery (artifact ID 17989062980), 36,803,298 bytes.
- Inner package: JILI-737-public-client-assets.zip, 37,023,235 bytes; SHA-256 1cc1b98581a7db3b914f997de31a12f8b8fedd9208260e752c867530be7b3782.
- Consolidated manifest contains 924 repository files and 789 extracted archive entries. 16 ZIP archives passed CRC validation; the separate Spine WASM binary was decoded and SHA-256 recorded.
- Inner ZIP integrity test passed with no corrupt entries.
- Package is a consolidated public static client-resource recovery bundle. It is not a standalone playable build and does not contain provider server source, authoritative RNG, wallet settlement, or provider launch integration. Gameplay remains unverified.
