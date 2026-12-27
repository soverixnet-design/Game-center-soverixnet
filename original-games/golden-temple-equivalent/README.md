# Golden Temple — Original Equivalent (demo)

This is an independent clean-room implementation based only on the publicly described high-level mechanics: a six-column cascading slot grid, expansion from three to six rows, up to 46,656 ways at 6×6, and a free-game feature. It does not contain JILI source code, proprietary art, hidden server logic, or an authorized provider integration.

## Run locally
- Node.js 20+
- `npm test`
- `npm start`
- API listens on port 4177. Serve this folder's static files from the same origin (for example `npx http-server . -p 4177` is not sufficient because it conflicts with the API); use a reverse proxy/static host that routes `/api/*` to the Node server and the remaining paths to this folder.

The server stores demo credits and round history in `data/demo-state.json`. This is a single-process local demo store, not production multi-instance persistence. No real-money wagering or cash-out exists. The exact original paytable, RTP, bonus triggers, symbol weighting, and provider-side settlement are not public in the observed capture and are not represented as recovered facts.
