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
- The game-specific `game` bundle is now recovered partially: its manifest, loader and 44 of 45 declared import packs are preserved.
- No gameplay test was performed; this is **not** a complete or playable package.

Transient SSO query strings were intentionally not stored or reused. No authentication or access controls were bypassed.


## Additional files preserved in the next pass

- `assets/main/index.9dcb0.js` — 476,211 bytes.
- `src/settings.3e694.json` — 21,404 bytes.
- `src/chunks/bundle.18d0b.js` — 110,915 bytes.
- `assets/internal/index.58359.js` — 7,773 bytes.
- `assets/internal/import/0c/0ca60d3e4.828c7.json` — 158,889 bytes.
- `assets/main/native/f6/f682feac-5c28-477b-8a10-03cce06eebba.47bbc.webp` — 92 bytes (captured response representation; verify actual binary decoding before runtime use).

These are preserved client resources, not proof of a complete game package. The main game-specific bundle, full native asset set, launch configuration and an end-to-end gameplay test remain outstanding.


## Game bundle resources preserved — 2026-12-26

The public Cocos `game` bundle manifest `assets/game/config.2f8ed.json` was accessible (HTTP 200) and declares 820 UUID entries. The game loader `assets/game/index.2f8ed.js` and 44 of 45 declared game import packs were preserved. One declared pack (`095e6da4e.68034.json`) returned HTTP 404. The manifest lists 345 native versions; 2 native resources have been captured so far. The native resources were captured as base64 text and require binary decoding before runtime use.

**Status:** substantially expanded partial client recovery; still not a complete or playable package. Manifest-to-file reconciliation, remaining native resources, launch requirements, and end-to-end gameplay validation remain outstanding. Temporary SSO query parameters were not saved or reused.


## Import-pack inventory update

- Declared game import packs: 45.
- Publicly retrieved and preserved: 44.
- Unavailable on the public static path (HTTP 404): `assets/game/import/09/095e6da4e.68034.json`.
- Native versions referenced by the game manifest: 345.
- Native resources preserved so far: 2 (captured as base64 text; decode/verify before runtime use).

The 44 preserved import resources are stored under `recovery/737/assets/game/import/`. The one 404 resource is marked missing rather than fabricated.


## Full game ZIP bundle captured — 2026-12-26

The public free-trial browser session reached the live Cocos canvas and exposed the actual game bundle archive at `assets/game/game.2f8ed.zip`. The archive was captured from the public network response and committed as a **binary Git blob** at `recovery/737/assets/game/game.2f8ed.zip` (95,206 bytes). This is the first preserved complete ZIP bundle resource for this title; it has not yet been unpacked and reconciled against every manifest reference, so the full client package is not yet marked complete.

The manifest declares 45 import packs. 44 corresponding JSON packs are preserved in the repository; `assets/game/import/09/095e6da4e.68034.json` returned HTTP 404 from both public host variants tested. The manifest references 345 native versions; 2 native files are preserved so far. The trial browser also loaded the Cocos runtime and Spine WASM. No session credential or token was stored.

**Next verification:** unpack the ZIP, compare its contents with the 820-UUID manifest, retrieve the remaining native assets from the live public resource list, and perform an independent local launch test. The package remains partial until those checks pass.


## ZIP contents verified in the live browser — 2026-12-26

The browser's loaded `fflate` library successfully opened `game.2f8ed.zip` in memory. The archive contains 18 entries totaling 363465 uncompressed bytes: 5 import `.bin` packs and 13 native `.bin`/`.plist` assets. Crucially, the import payload whose standalone JSON URL returned HTTP 404 (`095e6da4e.68034`) is present inside the archive as `import/09/095e6da4e.68034.bin`. Therefore the payload is not considered missing; the standalone JSON endpoint is unavailable, but its matching binary payload is preserved inside the ZIP.

The archive itself is committed as a binary file. Its 19 entries have been inventoried in `GAME-ZIP-ENTRY-INVENTORY.json`; they have not yet been expanded into individual repository files. The game's manifest references 345 native versions, so archive extraction and full native-resource reconciliation remain necessary. The game is still marked partial and not independently playable-tested.


## Native asset recovery follow-up (2026-12-26)

- Generated `NATIVE-ASSET-INVENTORY.json` directly from the recovered Cocos game manifest: 345 native asset references, all 345 UUIDs unique.
- The inventory records each UUID, version hash, resource path and Cocos resource type. File extensions are deliberately left unresolved until confirmed from the bundle runtime mapping or a successful public fetch; no guessed binary files are presented as recovered.
- Native asset fetching could not continue in this run because the connected Firecrawl account returned an insufficient-credits response before the requests were executed. No additional native resources were retrieved in this run.
