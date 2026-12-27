# Golden Temple — Original Equivalent (demo)

This is an independent clean-room implementation based only on publicly described high-level mechanics: a six-column cascading slot grid, expansion from three to six rows, up to 46,656 ways at 6×6, and a free-game feature. It does not contain JILI source code, proprietary art, hidden server logic, or an authorized provider integration.

## Run locally
- Node.js 20+
- Extract this ZIP.
- In this folder run `npm test` to run the included tests.
- Run `npm start`.
- Open `http://localhost:4177/` in your browser.

The server stores demo credits and round history in `data/demo-state.json`. This is a single-process local demo store, not production multi-instance persistence. No real-money wagering or cash-out exists. The exact original paytable, RTP, bonus triggers, symbol weighting, and provider-side settlement are not public in the observed capture and are not represented as recovered facts.
