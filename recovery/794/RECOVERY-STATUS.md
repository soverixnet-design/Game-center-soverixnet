# JILI game 794 — partial public client asset recovery

Date: 2026-12-26

## Scope
Catalogue ID: 794  
Title: Chicken Dash Jackpot  
Engine: Cocos Creator 3.8.8

## Files preserved in this repository
- `recovery/794/assets/game/config.ab553.json` — public game bundle manifest.
- `recovery/794/assets/game/import/0a/0a2f7f272.e4ce8.json` — publicly accessible import bundle.

## Manifest findings
- 788 UUID entries in the game manifest.
- 9 import-pack version entries.
- 366 native asset version references.
- The accessible import pack contains 380 UUID records and serialized game objects, including sprite frames, textures, fonts, prefabs, audio clips, Spine data, and game UI/gameplay structures.

## Access verification
The following eight import-pack URLs derived from the manifest returned HTTP 404 when requested directly:
- `import/03/03a10b8f0.5777a.json`
- `import/54/544IxVQxVNorYqqWMs5EKl.8f88a.json`
- `import/60/60F19hQdpBvLWRlbQxi7G4.23c7a.json`
- `import/72/72QouEQNpOI6q4itp4JuA4.9a339.json`
- `import/76/76/6Hw+4BGrKrhZrRUkfx7.4b009.json`
- `import/b8/b8OANPaT9KoKAl1LHwSTTS.69168.json`
- `import/c5/c53L+bobNFc61GBN6fb4XZ.17dd8.json`
- `import/eb/ebhH1Mr9xOuKZpJQg/jj6V.4796b.json`

Sample native-asset paths derived from the manifest also returned HTTP 404. Therefore this is a partial client asset recovery, not a complete playable game package. Do not mark game 794 as recovered or enable launch until all required import packs, native resources, and the authorized runtime integration are available and tested.

## Security
No temporary SSO key was stored in this repository. No session-protected APIs were bypassed.


## Expanded public client recovery — 2026-12-26

Preserved in addition to the earlier files:
- `assets/game/game.ab553.zip` — binary game bundle, 152,899 bytes.
- `assets/game/index.ab553.js` — game bundle loader.
- `cocos-js/cc.5729c.js` — Cocos runtime.
- `cocos-js/assets/spine-CC34fKUR.wasm` — Spine WASM runtime.

The ZIP was opened with the game's loaded `fflate` library. It contains 29 entries: 8 import `.bin` packs and 21 native `.bin`/`.plist` resources. The 8 import payloads whose standalone JSON endpoints had returned 404 are present in the ZIP; with the previously preserved large JSON import pack, all 9 manifest import-pack entries are accounted for. The manifest references 366 native versions, so the 21 ZIP native resources are only a partial native recovery. No standalone gameplay test has been performed.


## Public font binaries added — 2026-12-27

The public font capture workflow completed successfully and verified both font binaries for this game: `bahnschrift.ttf` (371,380 bytes, SHA-256 `bff1ca87ea35e376691498c618556411f0ee71784b32aa351e6e8f9e8bd609dd`) and `MyriadProBold.ttf` (96,484 bytes, SHA-256 `ede2a5dcff2822ef16620cfcee512927bcd91891d00a163996c7a518e8ee1160`). Both are saved under `recovered-native/`. These add two verified client assets; they do not verify gameplay or provider server logic.
