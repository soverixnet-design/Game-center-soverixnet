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
