# JILI Seamless Staging Adapter — Implementation Skeleton

Status: **scaffold only**. This file deliberately contains no provider credentials, live endpoints, signing implementation, or production wallet writes.

## Scope and safety boundary

- Integrate only the 276 records in `data/jili-catalog.json`.
- Keep this adapter separate from Sharika and its production D1 wallet.
- Use a dedicated staging database and isolated test accounts.
- Do not scrape, proxy, iframe, or reuse one-time launch URLs as permanent game assets.
- Do not enable real-money play until commercial authorization, jurisdiction review, and provider onboarding are confirmed.

## Provider onboarding inputs (must be supplied by JILI)

Store these as deployment secrets/configuration, never in Git or browser code:

- `JILI_ENV=sandbox`
- `JILI_API_BASE_URL`
- `JILI_AGENT_ID`
- `JILI_AGENT_KEY`
- `JILI_OPERATOR_CALLBACK_USERNAME` / `JILI_OPERATOR_CALLBACK_PASSWORD` (only if enabled)
- Approved outbound IP / allowlist details

The public onboarding guide says the operator must obtain AgentId, AgentKey, and test/production API endpoints from JILI. Treat the guide and OpenAPI file as integration references; confirm the currently applicable version and credentials with JILI before implementation.

## Adapter contract

The route names below are internal placeholders. Match exact HTTP methods, parameter names, signing rules, response envelopes, and error codes to the provider's current OpenAPI spec before exposing them.

| Internal route | Responsibility | Required behavior |
|---|---|---|
| `POST /callbacks/jili/auth` | Authenticate provider player | Resolve an existing staging player; return the staging balance and currency |
| `POST /callbacks/jili/bet` | Debit stake / apply settlement | Atomic transaction; idempotent by provider round/order identifier |
| `POST /callbacks/jili/cancelBet` | Reverse a prior transaction | Idempotent reversal; never refund an unknown or already-reversed transaction twice |
| `POST /api/jili/launch` | Request a game session | Validate signed-in player and catalogue ID; request a fresh one-time launch URL server-side |

## TypeScript boundary (provider payloads intentionally opaque)

```ts
export type ProviderPayload = Record<string, unknown>;

export interface StagingPlayer {
  id: string;
  providerAccount: string;
  currency: string;
}

export interface StagingWallet {
  getBalance(playerId: string, currency: string): Promise<string>;
  applyRoundOnce(input: {
    idempotencyKey: string;
    playerId: string;
    currency: string;
    debit: string;
    credit: string;
    rawProviderReference: string;
  }): Promise<{ balance: string; alreadyApplied: boolean }>;
  reverseOnce(input: {
    idempotencyKey: string;
    originalReference: string;
    playerId: string;
    currency: string;
  }): Promise<{ balance: string; alreadyReversed: boolean }>;
}

export interface JiliProviderClient {
  // Implement only from the currently approved OpenAPI spec and test vectors.
  listGames(currency: string): Promise<unknown>;
  createOneTimeLaunch(input: {
    token: string;
    gameId: number;
    lang: "en-US";
    homeUrl?: string;
    platform?: string;
  }): Promise<{ launchUrl: string }>;
}

export interface CallbackVerifier {
  // Must validate the provider's exact signature/key scheme and replay window.
  verify(request: Request, rawBody: string): Promise<boolean>;
}

export interface JiliAdapterDependencies {
  players: {
    findByProviderAccount(account: string): Promise<StagingPlayer | null>;
  };
  wallet: StagingWallet; // MUST point only to isolated staging storage.
  provider: JiliProviderClient;
  verifier: CallbackVerifier;
}
```

## Transaction invariants

1. Parse and validate amounts as decimal strings / fixed-precision integers; never use JavaScript floating-point arithmetic for wallet amounts.
2. Verify the provider signature before reading or mutating wallet state.
3. Enforce unique idempotency keys at the database layer, not only in application memory.
4. Apply debit, credit, ledger entry, and round status in one database transaction.
5. A retry with the same provider round/order key returns the original outcome and must not debit or credit again.
6. A cancel callback checks the original transaction and creates at most one compensating reversal.
7. Persist provider identifiers as strings; do not coerce potentially large IDs into JavaScript numbers.
8. Reject unknown player, currency mismatch, malformed amount, stale timestamp, invalid signature, and duplicate conflicting payloads.
9. Keep an append-only audit record with request hash, provider reference, decision, and timestamp; redact tokens and keys.
10. Never connect this staging adapter to Sharika's production D1 wallet.

## Required staging tables

- `jili_staging_players`: internal player ID, unique provider account, currency, status.
- `jili_staging_rounds`: provider round/order ID (unique), player ID, currency, debit, credit, state, payload hash.
- `jili_staging_ledger`: immutable transaction rows, unique idempotency key, signed amount, balance-after.
- `jili_staging_callbacks`: callback request hash, signature result, outcome, received-at timestamp.
- `jili_staging_launches`: catalogue ID, provider GameId, player ID, launch status, created-at; do not log the one-time URL or token.

## Test gates before any provider sandbox call

- [ ] Confirm written permission / commercial agreement and supported operating jurisdictions.
- [ ] Obtain sandbox endpoint, AgentId, AgentKey, exact current OpenAPI revision, and test vectors directly from JILI.
- [ ] Confirm the provider's current 276-title mapping; catalogue IDs are not assumed to equal provider GameIds.
- [ ] Implement and pass signature test vectors, including UTC-4 date handling if required by the current spec.
- [ ] Test auth: valid player, unknown player, locked player, wrong currency.
- [ ] Test bet: debit only, debit+settlement, insufficient balance, retry, concurrent duplicate, large round ID.
- [ ] Test cancel: original exists, original absent, duplicate cancel, cancel after settlement.
- [ ] Test provider timeout and callback retry without duplicate ledger entries.
- [ ] Confirm launch URL is generated fresh for each launch and never cached/replayed.
- [ ] Verify all writes remain inside staging; run a production-resource diff proving no Sharika changes.

## Current blocker

The catalogue inventory is recoverable, but the project still lacks verified JILI-issued sandbox credentials and a confirmed provider GameId mapping for the 276 catalogue records. Therefore this scaffold is not deployable and does not claim any game is recovered or playable.

## Reference material

- JILI onboarding guide: https://wbgame.tadagaming.com/sss-doc/SSS_Seamless_Onboarding_Guide_TW.html
- JILI OpenAPI YAML: https://wbgame.tadagaming.com/sss-doc/openapi/SSS_Seamless_OpenAPI_EN.yaml
- Public catalogue inventory: `data/jili-catalog.json`
