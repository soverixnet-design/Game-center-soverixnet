# Plinko Football — Original Game Package

An independently implemented, browser-playable Plinko-style football arcade demo. This package does not contain JILI source code, artwork, audio, or other proprietary assets.

## Run locally

Requirements: Node.js 20 or newer.

```sh
npm test
npm start
``

Open http://localhost:8787 in a browser. No third-party npm packages are required.

## Game and server features

- Responsive browser game board with animated ball and peg-collision visuals.
- Eleven symmetric multiplier slots.
- Server-authoritative outcome selection using Node.js cryptographic randomness.
- Server validates each bet (whole numbers from 1 to 1,000 virtual coins) and calculates payouts.
- Per-player demo balance and recent round history.
- JSON persistence with atomic temporary-file replacement.
- Serialized state mutations so simultaneous requests cannot spend the same in-memory balance or overwrite each other's state snapshots.
- Automated tests for board configuration, outcome validity, concurrent HTTP rounds, balance accounting, invalid bets, and persistence reload.

## Storage and deployment limits

The default state directory is `./data`. Set `DATA_DIR` to a persistent writable directory when running the server elsewhere. Back up this directory.

This JSON-backed implementation is designed for a single Node.js process and demonstration use. It is **not** a multi-instance production database: do not run multiple server processes against the same data directory. A production deployment needs a transactional database, authentication, rate limiting, operational monitoring, backups, and an independently reviewed fairness model.

The client animation only visualizes the slot already selected by the server; it does not determine the outcome. All coins are virtual demo points with no cash value. There are no deposits, withdrawals, or real-money wagering features.
