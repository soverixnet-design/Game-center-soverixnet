# JILI 731 launch-readiness audit

Date: 2026-12-27  
Game: Plinko Football (catalogue ID 731)  
Scope: public client assets and legitimate public/authorized launch only.

## Result

**Status: blocked — bootstrap dependencies and authorized launch context are not present in the preserved package.**

No local gameplay harness was created because a harness built from the currently captured files would fail before the game scene is initialized and could falsely suggest the recovered package is playable.

## Verified preserved bootstrap files

The repository contains these public initial-load files:

- `recovery/731/firecrawl-network/plinkofootball/index.9244b.js`
- `recovery/731/firecrawl-network/plinkofootball/application.d5966.js`
- `recovery/731/firecrawl-network/plinkofootball/src/system.bundle.543e6.js`
- `recovery/731/firecrawl-network/plinkofootball/src/settings.2f893.json`
- `recovery/731/firecrawl-network/plinkofootball/src/import-map.5f72e.json`
- `recovery/731/firecrawl-network/plinkofootball/cocos-js/spine-BGFFnNyc.js`
- `recovery/731/firecrawl-network/plinkofootball/cocos-js/spine.wasm-CwfEpiCe.js`

The settings file identifies Cocos Creator 3.8.8 and declares project bundles `internal`, `main`, and `game`, with `main` preloaded. The import map resolves the Cocos engine module.

## Missing dependencies

The reconstructed package currently contains only:

- `assets/game/` — game config, loader, ZIP, import resources, native resources
- `cocos-js/` — Cocos engine runtime and Spine WASM

It does not contain the `main` or `internal` project bundles required by the captured settings.

The captured application bootstrap also dynamically requests the public remote `aeon/3.8/web-mobile` bootstrap:
- `assets/versions.json`
- versioned `src/chunks/bundle.<hash>.js`
- `assets/aeon-script/config.<version>.json` and `index.<version>.js`
- `assets/aeon-loading/config.<version>.json` and `index.<version>.js`

The remote host is selected from runtime host information and may depend on `LobbyData.cdnHost`. The preserved initial-load capture does not include those versioned remote files or the full legitimate launch context.

## Safe next step

Continue only with public, unauthenticated requests to the official trial route and exact bootstrap URLs it exposes. Preserve any newly returned files with response status, byte length, and SHA-256. If the official trial requires a provider-issued session or launch context, obtain it through the provider's authorized flow; do not synthesize tokens, spoof sessions, or bypass access controls.

## Verification boundary

- Native mapping: 274/274 mapped, zero unresolved.
- Reconstructed client-asset package: assembled; per-file manifest recorded.
- Local harness: not created; required project/bootstrap dependencies are missing.
- Standalone package: not verified.
- Authorized provider launch: not verified.
- Runtime rendering, audio playback, and gameplay: not verified.
- Sharika Android app and production D1 wallet: untouched.
