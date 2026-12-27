# Original Plinko Football

Independent original arcade demo; no JILI source code, artwork, audio, or proprietary assets are included.

## Run
- Node.js 20+
- `npm test`
- `npm start`
- Open `http://localhost:8787`

## Included
- Responsive browser game board with peg-collision ball animation
- Eleven multiplier slots
- Server-authoritative result selection using Node crypto
- Persistent demo coin balances and last 500 rounds in atomic JSON storage
- Bet validation, insufficient-balance handling, and automated tests

Set `DATA_DIR` to a persistent writable directory in production. The default is `original-games/plinko-football/data`. Back up this directory. The JSON store is intended for a single Node process and demo use, not multi-instance production.

All coins are virtual demo points with no cash value. The animation visualizes the server-selected slot; it is not a source of randomness or a provably-fair physical simulation.
