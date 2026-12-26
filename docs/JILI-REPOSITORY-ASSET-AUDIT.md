# JILI Repository Asset Audit

Date: 2026-12-26
Repository: `soverixnet-design/Game-center-soverixnet`
Branch: `jili-catalog-inventory`
Audited tree commit: `d2e54e808be8fa90305ea4c9d172bdc8ab632193`

## Result

The complete Git tree contains 87 entries: 71 files and 16 directories.

The tree contains the JILI catalogue metadata and recovery tracker, but no identifiable JILI game-engine package or source bundle. The repository file inventory contains no game-package artifacts such as ZIP archives, WASM modules, Unity bundles, compiled game data, or provider engine loaders.

## What is present

- `data/jili-catalog.json`: catalogue metadata.
- `data/jili-recovery-status.json`: 276-title recovery tracker.
- `data/jili-trial-audit-partial.json`: partial public trial-page observations.
- `lobby/index.html`: static catalogue lobby scaffold; it does not contain game engines.
- `demos/royal-battle-3d/`, `demos/royal-crystal-run-3d/`, `demos/royal-roulette-3d/`, and `demos/royal-slots-3d/`: four locally named demo experiences. The repository tree provides no evidence that these are JILI titles or that they correspond to any of the 276 catalogue IDs. They are therefore excluded from the JILI recovery count.
- `asset-library/` and `assets/`: site artwork, styles, and scripts; no evidence in the tree that these are JILI game packages.

## Recovery classification

| Evidence class | Count / status |
|---|---:|
| JILI catalogue records | 276 |
| Unique catalogue IDs | 276 |
| Identifiable JILI game packages in this repository tree | 0 |
| Local demo folders not proven to be JILI | 4 |
| Deployed playable JILI titles from this repository | 0 |

A catalogue entry, cover image, public trial-page shell, or temporary launch/session URL is not a recoverable game package. A real recovery candidate must include the game runtime/assets and a lawful, stable way to launch and operate it.

## Next safe technical step

Continue searching only for original game source/packages or authorized provider/aggregator delivery artifacts. For an operator integration, obtain the provider's actual onboarding documentation, credentials, sandbox, and permission to distribute the titles. Do not treat temporary trial SSO URLs as permanent launch links, and do not copy protected game code or bypass access controls.

No production Worker, D1 database, R2 bucket, or Sharika application resource was changed during this audit.
