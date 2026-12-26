# JILI 276 Catalogue Metadata Audit

Checked: 2026-12-26  
Branch: `jili-catalog-inventory`  
Source file: `data/jili-catalog.json`

## Verified catalogue integrity
- Total records: **276**
- Unique IDs: **276**
- Duplicate IDs: **0**
- Duplicate names (case-insensitive): **2**
- Records with missing/empty cover URL: **1**
- Records with missing intro image: **0**
- All records are catalogue metadata; this audit does not establish that any title is playable or that image/game assets may be redistributed.

## Category distribution
- Category type 0: **18**
- Category type 1: **153**
- Category type 2: **17**
- Category type 3: **22**
- Category type 5: **20**
- Category type 6: **12**
- Category type 7: **34**

## Cover-image source hosts


## Recovery classification
- Catalogue record: present.
- Cover/intro metadata: 275/276 have a non-empty cover URL; 276/276 have an intro image field.
- Standalone game engine/package: **not verified by this metadata audit**.
- Authenticated launch integration: **not verified by this metadata audit**.
- Wallet callbacks/backend: **not verified by this metadata audit**.

## Next safe technical action
Use this catalogue as the reconciliation baseline when authorized game-package or provider/aggregator records are supplied. Match on catalogue ID and title, then record provider game code, package/asset source, launch method, sandbox status, and evidence for each title. Do not treat public trial links or temporary session tokens as permanent game delivery.

## Scope protection
This audit concerns only the 276-title JILI catalogue. It does not modify Sharika, production D1, or unrelated game collections. No paid scraping was performed for this audit.
