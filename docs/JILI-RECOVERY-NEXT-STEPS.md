# JILI 276 Recovery — Current Technical Status

Last checked: 2026-12-26

## Scope
- Recover only the 276 entries in `data/jili-catalog.json`.
- Target is a separate, rebranded website.
- Do not merge these titles into Sharika or any other game collection.
- Do not modify Sharika production D1, app, or unrelated Cloudflare Workers/R2 buckets.

## Verified inventory
- Public catalogue source: https://jiligames.com/api/games?lang=en-US
- Catalogue entries: 276
- Unique game IDs: 276
- Full standalone JILI packages recovered: 0
- Partial public trial-route fetches: 35 completed; 241 cancelled to avoid further paid scraping.
- Canvas/Cocos container separately observed for IDs: 794, 253, 259, 297. This is not proof of complete gameplay or package recovery.
- Existing R2 inspection: 5,454 objects across 12 buckets; no JILI package found.
- GitHub and Dropbox searches: no additional JILI packages found.
- A pair of Super Ace-named image files in the Streamplay bucket have a non-JILI source URL and are excluded from this project.

## Important technical distinction
The public catalogue is metadata (IDs, names, images), not the HTML5 game engines, asset bundles, game server, or wallet integration. A temporary trial launch URL is not a durable self-hosted game package.

Public operator/provider integration information indicates that production game access is normally delivered through a provider or authorized aggregator API. Typical integration includes:
1. Provider game list and provider-specific game codes.
2. Authenticated launch/session URL generation.
3. Player identity and wallet callbacks.
4. Bet, win, rollback/cancel, and round-history reconciliation.
5. Sandbox testing and production approval.

Third-party integration pages are not official JILI technical specifications. Exact endpoint names, signatures, payloads, credentials, and permitted branding/distribution must come from the user's authorized provider/aggregator onboarding documents. Do not invent these values or use trial session tokens as permanent links.

## Next implementation sequence
1. Obtain/locate the authorized JILI or aggregator integration package and sandbox credentials.
2. Map all 276 catalogue IDs to the provider's actual game codes; record availability per title.
3. Build a separate JILI lobby using the recovered catalogue metadata and new brand identity.
4. Implement launch/session handling and the documented wallet callbacks only after the actual specification is available.
5. Test each title and its bet/win/rollback/history flows in sandbox.
6. Deploy the separate site only after package/API access, testing, and applicable market authorization are verified.

## Cost and change controls
- A previous Firecrawl batch consumed 34.5 credits and was stopped after 35 route fetches. Do not run further paid scraping without the user's explicit informed approval.
- No game package has been deployed.
- No Cloudflare Worker, R2 object, D1 wallet, or Sharika app was modified during this audit.
- Do not claim a title is recovered unless its complete authorized package or working authorized launch integration is verified.
