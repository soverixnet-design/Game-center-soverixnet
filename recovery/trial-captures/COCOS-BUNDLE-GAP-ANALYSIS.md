# JILI Cocos bundle gap analysis

Generated: 2026-12-27  
Scope: public static captures only; catalogue IDs 112, 118 and 5.

## Journey West M — ID 112

- Public trial page title: `JourneyWestM`
- Captured: 20 files / 885,865 bytes / 0 reported capture errors
- Cocos launch scene: `db://assets/Scene/MainView.fire`
- Bundle versions: internal `803f8`, main `990fe`, Game `116fe`
- `hasResourcesBundle=false`; `hasStartSceneBundle=false`; `remoteBundles=[]`; `subpackages=[]`; `jsList=[]`
- Missing from the current capture: Cocos engine runtime, versioned internal/main/Game bundle payloads, launch scene and serialized dependencies.

## Big Small — ID 118

- Public trial page title: `TaiXiu`
- Captured: 20 files / 622,408 bytes / 0 reported capture errors
- Cocos launch scene: `db://assets/Scene/MainView.fire`
- Bundle versions: internal `803f8`, main `244d7`, Game `63723`
- `hasResourcesBundle=false`; `hasStartSceneBundle=false`; `remoteBundles=[]`; `subpackages=[]`; `jsList=[]`
- Missing from the current capture: Cocos engine runtime, versioned internal/main/Game bundle payloads, launch scene and serialized dependencies.

## Technical finding

The captured `main.*.js` uses Cocos `cc.assetManager`: it initializes bundle versions, loads the internal bundle, then loads the main bundle and launches `MainView.fire`. The settings file provides version identifiers, not direct public bundle URLs. The `Game` bundle is listed in `bundleVers`, but the captured static files do not establish when or how it is loaded.

The existing capture process does not execute JavaScript. It therefore cannot observe computed asset-manager requests. No guessed or brute-forced bundle URLs will be used.

## Hot Chilli — ID 5

- Captured: 0 files / 0 bytes / 0 reported errors.
- The anonymous public capture returned an empty page title and no HTML/CSS-referenced assets. This does not establish that no public resources exist.

## Next controlled steps

1. Inspect publicly served HTML and linked JavaScript for literal manifest or bundle URLs.
2. Capture only URLs directly established by those public source files, with bounded file sizes.
3. If Cocos computes the required URLs at runtime and no public source exposes them, record them as unavailable instead of guessing.
4. Repeat one anonymous public-page check for Hot Chilli and retain the zero-file result if unchanged.

## Verification boundary

- Complete packages verified: **0**
- Authorized launch integrations verified: **0**
- Gameplay verified: **0**
- Login/private API/access-control bypass: **not used**
- Sharika app, Cloudflare Workers and production D1 wallet: **not modified**
