# JILI game 731 — public client asset recovery

Date: 2026-12-27

## Scope

- Catalogue ID: 731
- Title: Plinko Football
- Engine: Cocos Creator 3.8.8
- Source: public, unauthenticated game-trial assets only.
- No authenticated launch, wagers, bets, payments, or access-control bypasses.
- No Sharika Android app or Production D1 wallet changes.

## Native asset recovery

- Live game config references audited: 274 unique native resources.
- Canonical mapping: `firecrawl-network/NATIVE-274-REFERENCE-MAPPING-2026-12-26.json`.
- **274/274 native references mapped; 0 unresolved.**
- All 274 mapped native assets are present in the reconstructed package and individually SHA-256 verified.
- The original 222-native archive is preserved in 9 Base64 parts; its SHA-256 is `6d860e9aed75689fc3aed39b0cb6f179016dff60407460cf6c2becc67f39fbc0`.
- The original startup ZIP contains 30 entries (5 import binaries and 25 native resources).
- All six game import resources are preserved (five ZIP binaries plus the large JSON import).
- 50 custom-extension assets were recovered as MP3 audio, SHA-256 verified, and ffprobe validated.
- Two font files and four additional native captures are included in the canonical mapping; no duplicate counting.

## Public bootstrap recovery — 2026-12-27

- Public bootstrap report: `public-bootstrap/RECOVERY-REPORT.json`.
- **62/62 public bootstrap assets returned HTTP 200 and were SHA-256 recorded.**
- Total captured public bootstrap bytes: 10,639,151.
- Preserved the official trial HTML shell at `public-bootstrap/trial-shell.html`; its redirected URL query string was not stored.
- Captured Cocos browser bootstrap, SystemJS, settings/import map, Spine JS/WASM wrappers, Cocos fflate plugin, official logo, project main/internal bundles, import packs, four main native textures, project chunk, aeon versions manifest, and all versioned aeon core/feature bundles.
- No SSO/demo session key was saved or reused.

## Reconstructed package

- Package root: `recovery/731/package/`.
- Includes the game bundle, all 274 mapped native files, six game import resources, Cocos runtime, Spine WASM, browser bootstrap, official HTML shell, project main/internal bundles and import packs, aeon shared runtime and feature bundles, fflate plugin, and logo.
- **369 files total** including the package manifest.
- `PACKAGE-MANIFEST.json` contains SHA-256 entries for the other 368 files; those files total 27,437,384 bytes. The manifest itself is 73,471 bytes.
- Total package size including the manifest: **27,510,855 bytes**.
- Package assembly workflow run: `52003841017` — success.
- Package status: `package/PACKAGE-STATUS.json`.

## Runtime verification

- Official public trial smoke test: workflow run `52002569570` — success.
  - Public trial route returned through its official redirect.
  - Browser observed `LoadScene db://assets/Game.scene`.
  - No page errors or failed JILI requests were recorded.
  - No clicks, bets, forms, purchases, or login actions were performed.
- Local reconstructed package boot: workflow run `52003656573` — success.
  - Opened `package/index.html` on a local static server with no SSO key and no provider session.
  - Browser observed `LoadScene db://assets/Game.scene`.
  - 30 local responses returned HTTP 200; 0 local HTTP 404; 0 page errors.
  - External Google Analytics was blocked; it is not required for the local client boot.

## Current verification boundary

- Native mapping and per-file integrity: **verified 274/274**.
- Public bootstrap assets: **verified 62/62**.
- Package manifest: **verified 368/368 entries**.
- Local Cocos client boot and Game.scene load: **verified**.
- Official public trial Game.scene load: **observed**.
- Standalone playable package: **not verified**.
- Provider-authorized launch integration: **not verified**.
- Actual in-game interaction, round execution, audio playback, and gameplay: **not verified**.

The local boot test proves that the reconstructed static client reaches the Cocos Game.scene without a provider session. It does not prove that the game can start or complete a round. Any gameplay test must use a legitimate provider-issued demo/launch context; do not fabricate or reuse SSO tokens.

## Passive lazy-asset observation — 2026-12-27

- Workflow run: `52004223002` — success.
- Audit report: `lazy-asset-audit/PASSIVE-AUDIT-2026-12-27.json`.
- Reopened the reconstructed package locally and observed it pass `LoadScene db://assets/Game.scene` after 1.184 seconds.
- During a 60-second passive observation, 29 local responses returned HTTP 200; 0 local HTTP 404; 0 page errors; 0 external successful responses.
- No additional delayed/lazy asset requests were observed in that window.
- The only failed request and console error was the intentionally blocked external Google Analytics script; it is nonessential to the local client.
- This audit found no missing local asset in the observed startup/scene path. It does not establish that every in-game screen or interaction has all required assets.
- No clicks, login, SSO, bets, payments, forms, or provider API actions were performed. Gameplay remains unverified.


## Reconciled package and shared-bundle inventory — 2026-12-27

The package metrics above were superseded by the current machine-generated status and manifest. Use these current values instead of the earlier 369-file / 27,510,855-byte figures:

- `package/PACKAGE-STATUS.json` reports **2,802 package files before the manifest**, totaling **100,660,222 bytes**; package metrics are marked verified.
- `package/PACKAGE-MANIFEST.json` records SHA-256 values for the packaged files.
- The public shared-bundle import report records **23/23 bundle configs fetched**, **253 import references**, **21 import files saved**, **232 unresolved**, and **7,877,929 bytes saved**. The report is `aeon-import-recovery/AEON-IMPORT-RECOVERY-REPORT.json`.
- The client contains the Cocos runtime, game bundle and compiled client-side resources. This is not the provider's server source, authoritative RNG, wallet settlement service, or a server deployment package.
- The local client boot and Game.scene load remain verified; **actual gameplay, complete shared-bundle assets, standalone operation, and provider-authorized launch remain unverified**.

A retry of the public unauthenticated shared-bundle import workflow was queued by commit `974129e6bbd159794e18a3f52e1fd4a23bf6f734`; no corresponding Actions run was visible at the time of this reconciliation. Do not count that retry as completed.


## Public font binaries added — 2026-12-27

The public font capture workflow completed successfully and verified both font binaries for this game: `bahnschrift.ttf` (371,380 bytes, SHA-256 `bff1ca87ea35e376691498c618556411f0ee71784b32aa351e6e8f9e8bd609dd`) and `MyriadProBold.ttf` (96,484 bytes, SHA-256 `ede2a5dcff2822ef16620cfcee512927bcd91891d00a163996c7a518e8ee1160`). Both are saved under `recovered-native/`. These add two verified client assets; they do not verify gameplay or provider server logic.
