# JILI 731 launch-readiness audit

Date: 2026-12-27  
Game: Plinko Football (catalogue ID 731)

## Public bootstrap recovery

The official public trial route was opened read-only. It redirected to the public game host `casino-wbgame.jiligames.com`. The redirected query string, including its temporary SSO/demo key, was not persisted or reused.

- Public bootstrap assets recovered: **62/62 HTTP 200**.
- SHA-256 recorded for all 62 assets.
- Captured bytes: **10,639,151**.
- Recovery report: `public-bootstrap/RECOVERY-REPORT.json`.
- Captured the official HTML shell, Cocos bootstrap, Cocos settings/import map, SystemJS, Spine wrappers/WASM, fflate plugin, official logo, project main/internal bundles, project import packs, four main native textures, project chunk, aeon versions manifest, and all versioned aeon core/feature bundles.

## Reconstructed local package

The package now contains:

- `index.html` and the Cocos browser bootstrap.
- `assets/game/` with the game config, loader, import resources and all 274 mapped native assets.
- `assets/main/` and `assets/internal/` with project bundle configs, indexes, import packs and main native textures.
- `src/` with Cocos settings, import map, SystemJS, project chunk and fflate plugin.
- `cocos-js/` with the engine, Spine JS/WASM wrappers and Spine WASM.
- `aeon/3.8/web-mobile/` with the version manifest, chunks, core, script/loading, and feature bundles.
- `logo/` with the public trial logo asset.

Package assembly run: `52003841017` — success.

Integrity:
- Native references: **274/274 mapped and SHA-256 verified**.
- Public bootstrap: **62/62 HTTP 200 and SHA-256 recorded**.
- Package manifest: **368/368 files hashed**.
- Package size: **27,510,855 bytes** including the 73,471-byte manifest.

## Browser verification

### Official public trial

Workflow run `52002569570` succeeded. The public route returned through its official redirect and the browser console recorded:

`LoadScene db://assets/Game.scene`

No page errors or failed JILI requests were recorded. No clicks, bets, forms, purchases, or login actions were performed.

### Local reconstructed package

Workflow run `52003656573` succeeded. The package was served locally and opened without an SSO key or provider session. The browser recorded:

`LoadScene db://assets/Game.scene`

Results:
- Navigation: HTTP 200.
- Local asset responses: 30 HTTP 200.
- Local HTTP 404: 0.
- Page errors: 0.
- External Google Analytics was blocked and is not required for local client boot.

This verifies the static Cocos client boot and Game.scene load. It does not verify game interactions, server-side round execution, audio playback, or a completed gameplay round.

## Remaining boundary

- Missing local main/internal project bundles: **none in the captured launch path**.
- Missing captured public aeon bootstrap dependencies: **none in the 62-file capture**.
- Provider-authorized session/launch integration: **not verified**.
- Actual gameplay: **not verified**.
- Standalone playable build: **not verified**.

Next valid step is to use a legitimate provider-issued demo/launch context for an actual game interaction test. Do not fabricate, replay, or reuse SSO tokens, and do not bypass provider access controls.
