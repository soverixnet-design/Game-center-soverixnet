# JILI game 731 — public client asset recovery

Date: 2026-12-26

## Scope
- Catalogue ID: 731
- Title: Plinko Football
- Engine: Cocos Creator 3.8.8
- Source: public, unauthenticated game trial assets only.
- No authenticated launch, wagers, bets, payments, or access-control bypasses.

## Preserved source files
- `assets/game/config.a8fda.json` — live game manifest (584 UUID entries).
- `assets/game/index.a8fda.js` — game bundle loader.
- `assets/game/game.a8fda.zip` — original 30-entry startup ZIP (5 import binary packs + 25 native resources).
- `assets/game/import/09/09642f7c3.7ae65.json` — large public import JSON.
- `cocos-js/cc.25ce2.js` — Cocos engine runtime.
- `cocos-js/assets/spine-CC34fKUR.wasm` — Spine WASM runtime.
- Public initial-load captures under `firecrawl-network/plinkofootball/`.

## Corrected native-reference status — 2026-12-26
- Live config references audited: 274 unique native resources.
- Canonical mapping: `firecrawl-network/NATIVE-274-REFERENCE-MAPPING-2026-12-26.json`.
- **274/274 references mapped; 0 unresolved.**
- 222 original native files have per-file SHA-256 records in `firecrawl-network/NATIVE-222-SHA256-MANIFEST-2026-12-26.json`.
- The last 50 `cc.Asset` resources were recovered by extracting custom hashed extensions from the public import JSON and applying the Cocos decoded-UUID native URL rule.
- All 50 returned HTTP 200, were saved, SHA-256 verified, and validated as MP3 audio streams by ffprobe.
- The 50 MP3 files total 44,690 bytes.
- Two separately recovered font files are also preserved: `bahnschrift.ttf` and `MyriadProBold.ttf`.
- Four previously supplemental captures (indices 286, 287, 300 and 311) are included in the canonical mapping; do not count them again.
- Earlier probe runs: hashed-path probe 17,500 requests; short-name probe 22,200 requests; those did not produce new candidates. Custom-extension probe: 250 requests, 50 valid assets.
- Do not use the former 224/274 or 228/274 status; those were superseded by the completed 274/274 mapping and final audit.

## Reconstructed package
- Package root: `recovery/731/package/`.
- `PACKAGE-STATUS.json` records archive verification, 274/274 native SHA-256 checks, and package contents.
- Package assembly workflow completed successfully (latest verified run `52000826145`).
- This is a reconstructed public client asset directory, not yet a standalone playable build.

## Original ZIP and import resources
- Original startup ZIP: 30 entries, 5 import binaries and 25 native resources; inventory at `GAME-ZIP-ENTRY-INVENTORY.json`.
- Large import JSON is separately preserved under `assets/game/import/09/`.
- The separate 222-native archive is Base64-split into 9 parts under `binaries/jili-731-native-assets-2026-12-26.zip.b64.part001` through `part009`.
- Archive size: 5,164,022 bytes; SHA-256: `6d860e9aed75689fc3aed39b0cb6f179016dff60407460cf6c2becc67f39fbc0`.
- Archive metadata: `binaries/NATIVE-ARCHIVE-MANIFEST-2026-12-26.json`.

## Current verification boundary
- Native-reference mapping and individual file integrity: **verified 274/274**.
- Custom MP3 format validation: **verified 50/50**.
- Reconstructed public client-asset package: **assembled successfully** at `recovery/731/package/`.
- Package contains 286 files (15,712,008 bytes), including 274 native assets (all SHA-256 verified), six import resources, game config/loader, Cocos runtime and Spine WASM.
- Package assembly workflow run: `52000826145` — success.
- Standalone package, authorized provider launch, runtime rendering, audio playback and gameplay: **not verified**.
- Standalone package: **not yet verified**.
- Authorized provider launch integration: **not verified**.
- In-game rendering, audio playback, and gameplay: **not verified**.

## Launch-readiness follow-up — 2026-12-27\n- Bootstrap audit: `LAUNCH-READINESS-2026-12-27.md`.\n- The captured settings require `main`, `internal`, and `game` project bundles; the reconstructed package currently contains only `game` plus the Cocos runtime.\n- Application startup also preloads versioned remote `aeon` chunks and `aeon-script` / `aeon-loading` bundles. These were not part of the preserved initial capture.\n- A local harness was not created because it would be incomplete and could not provide a valid runtime test. No session token was fabricated and no access controls were bypassed.\n\nNo production Sharika resources, Android app, or D1 wallet are part of this recovery task.
