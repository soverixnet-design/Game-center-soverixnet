# JILI game 731 — partial public client asset recovery

Date: 2026-12-26

## Scope
Catalogue ID: 731  
Title: Plinko Football  
Engine: Cocos Creator 3.x

## Files preserved
- `assets/game/config.a8fda.json` — game manifest (584 UUID entries).
- `assets/game/index.a8fda.js` — game bundle loader.
- `assets/game/game.a8fda.zip` — binary game bundle archive (279,410 bytes).
- `assets/game/import/09/09642f7c3.7ae65.json` — large public import JSON resource.
- `cocos-js/cc.25ce2.js` — Cocos engine runtime.
- `cocos-js/assets/spine-CC34fKUR.wasm` — Spine WASM runtime.

## ZIP inventory
The ZIP was opened with the game's loaded `fflate` library. It contains 30 entries: 5 import `.bin` packs and 25 native `.bin`/`.astc` resources. Together with the large JSON import resource, all 6 manifest import-pack entries are accounted for. The manifest references 274 native versions; 25 ZIP native assets are inventoried, so native reconciliation is incomplete.

## Status
This is a substantial partial client recovery, not a verified standalone playable package. Remaining native assets, any additional runtime/launch requirements, and an independent gameplay test remain outstanding. No temporary SSO key was saved or reused.
