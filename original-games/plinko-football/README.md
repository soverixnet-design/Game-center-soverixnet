# Original Plinko Football

Independent original arcade demo; it does not include JILI source code, artwork, audio, or proprietary assets.

## Run
- Node.js 20+
- `npm test`
- `npm start`
- Open `http://localhost:8787`

## Included
- Browser game board and animated ball drop
- Eleven multiplier slots
- Server-authoritative outcome selection using Node crypto
- Server-side demo coin balance and round history
- Bet validation and insufficient-balance handling
- Automated tests

All coins are virtual demo points with no cash value. The demo server stores balances in memory; restarting it resets balances.
