# JILI 276-Game Recovery — Seamless Integration Build Checklist

**Scope:** JILI catalogue only. This document is an implementation plan, not evidence that any game package has been recovered or that the operator is authorized.

## Current verified project state
- Catalogue inventory: 276 records / 276 unique catalogue IDs.
- Recovered game engines/packages: 0 confirmed.
- Trial route observations: 35 page fetches; a fetched page is not a playable game or a recovered package.
- Some trial pages expose a client canvas/Cocos container. That is only a client-rendering observation.
- No JILI AgentId, AgentKey, production credentials, sandbox credentials, operator callback credentials, or confirmed distribution agreement are present in this repository.
- Do not copy temporary launch URLs, SSO tokens, cookies, or session keys into the catalogue or source control.

## Integration boundary
Use an isolated JILI adapter service and isolated staging database. Do not connect this work to Sharika, Sharika's D1 wallet, production Workers, or any unrelated game collection.

### Provider-side calls
1. `POST /singleWallet/LoginWithoutRedirect` — request a fresh one-time launch URL for an authenticated player and a provider-issued GameId.
2. `POST /sss/GetGameList` — retrieve the GameIds actually enabled for the operator and currency.
3. Optional management calls only after confirmed requirements: kick member, kick all, member info, bet-record summary/detail.

The returned launch URL is single-use. Request a new one for each launch; never persist it as a reusable game URL.

### Operator callbacks to implement
- `POST /auth`: validate the provider-supplied player token/account and return the authoritative staging wallet balance.
- `POST /bet`: validate signature, currency, amount and account; atomically debit and record the transaction.
- `POST /cancelBet`: locate the original transaction and idempotently reverse it only when the original debit was applied.

Implement only from the exact current OpenAPI schema and test vectors supplied for this operator account. Do not guess field names, signature ordering, error codes, or response envelopes from third-party examples.

## Required safety and correctness controls
- Secrets only in server-side environment variables/secret manager; never in Git, browser JavaScript, logs, or client responses.
- HTTPS only. Verify provider signatures before processing any callback.
- Use database transactions for wallet mutation and ledger insertion.
- Enforce idempotency using provider round/order identifiers stored as strings (do not coerce large IDs into JavaScript Number).
- A repeated bet/cancel request must return the original outcome and must not debit/refund twice.
- Reject unknown account, currency, game ID, malformed amount, invalid signature, and replayed/expired launch sessions.
- Keep immutable audit records with request ID, provider round ID, account ID, amount, currency, action, result and timestamps; redact credentials and tokens.
- Add reconciliation reports comparing provider bet records against the staging ledger.
- Separate sandbox and production credentials, databases, domains and callback URLs.
- Add rate limits, request-size limits, timeouts, structured error handling and alerting.

## Staging acceptance tests
1. Signature test vectors pass exactly as documented by JILI.
2. A valid player auth returns the correct staging balance.
3. One bet decreases balance exactly once and creates one ledger entry.
4. Replaying the same bet returns the prior result with no second debit.
5. A valid cancellation restores the amount exactly once.
6. Replaying cancellation causes no second credit.
7. Unknown player, invalid signature, unsupported currency and insufficient balance are rejected.
8. Launch endpoint obtains a new single-use URL and does not cache it.
9. Game list shown in the lobby is limited to IDs returned for this operator/currency.
10. Reconciliation detects missing, duplicate and mismatched transactions.

## Go-live blockers — all must be cleared
- Written confirmation of rights to distribute and operate the requested JILI titles, territories and commercial terms.
- JILI-issued sandbox endpoint, AgentId, AgentKey, callback security settings and current OpenAPI/test vectors.
- Provider-confirmed game list and currency mapping for this account.
- Successful end-to-end staging tests and reconciliation sign-off.
- Provider IP allowlisting and explicit production approval.

## Catalogue status policy
Keep each of the 276 catalogue entries visible in the recovery tracker, but mark a title playable only after all of these are evidenced: provider-issued GameId available to this operator, valid launch URL issued by the authenticated API, successful sandbox gameplay, and confirmed transaction callbacks. A cover image, catalogue record, iframe, canvas element, or trial-page HTTP response is not proof of a recovered game.

## Next implementation sequence
1. Obtain the operator onboarding package and sandbox credentials from JILI through the authorized account channel.
2. Import the exact OpenAPI YAML and generate server-side request/response types.
3. Build the isolated staging adapter and ledger using those exact schemas.
4. Run the acceptance tests above.
5. Only then connect the 276-title lobby to provider-confirmed GameIds and mark individually verified titles playable.
