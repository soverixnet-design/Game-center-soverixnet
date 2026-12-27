# Golden Temple — Original Equivalent (demo)

This is an independent clean-room game, not the JILI original. It uses an original implementation of a six-column, 3–6 row cascading-ways slot concept with original emoji-based placeholder symbols and a locally invented demo paytable. It contains no JILI source, proprietary art, hidden server logic, provider integration, or real-money settlement.

## Included
- Six-column grid, expanding from 3 to 6 rows after a cascade win.
- Left-to-right consecutive-column ways evaluation; wild substitutes for regular paying symbols.
- Winning symbols are removed, surviving symbols drop, and new symbols refill the grid.
- Up to 8 cascades per paid/free round.
- Three or more scatters on the final board award 8 free rounds; free rounds use a 2× demo multiplier.
- Node.js server, serialized balance updates, persistent demo balance/history, reset endpoint, and browser client.

## Run
- Requires Node.js 20+.
- Run `npm test`.
- Run `npm start`.
- Open `http://localhost:4177/`.

The server stores demo credits and round history in `data/demo-state.json`. This is a single-process local demo store, not production multi-instance persistence. No cash-out or real-money wagering exists. The original JILI paytable, RTP, bonus triggers, symbol weighting, and provider-side settlement are not public in the observed capture and are not claimed as recovered facts.
