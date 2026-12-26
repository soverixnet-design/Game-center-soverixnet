# JILI Seamless API — Integration Findings

Date: 2026-12-26
Scope: JILI 276-title recovery project only.

## Newly located technical reference

A public onboarding guide and OpenAPI 3.0 document are available at:

- Onboarding guide: https://wbgame.tadagaming.com/sss-doc/SSS_Seamless_Onboarding_Guide_TW.html
- OpenAPI YAML: https://wbgame.tadagaming.com/sss-doc/openapi/SSS_Seamless_OpenAPI_EN.yaml

The guide identifies the integration as Jili seamless integration and describes an operator onboarding process. The documents are hosted on a third-party domain, so their applicability and currentness must be confirmed directly with JILI before production use. They are technical references, not proof that this project has operator authorization, credentials, or a commercial entitlement to the 276 titles.

## API shape described by the OpenAPI document

### Provider APIs called by the operator

- `POST /singleWallet/LoginWithoutRedirect`: obtains a one-time game launch URL. The guide says the returned URL can be used once only.
- `POST /sss/GetGameList`: lists titles playable for a specified currency.
- `POST /KickMember` and `POST /KickMemberAll`: session management.
- `POST /GetBetRecordSummary`, `POST /GetGameDetailUrl`, and related reporting endpoints.

Provider requests use form-urlencoded fields with `AgentId` and `Key`. The API root, test and production endpoints, AgentId and AgentKey are supplied during onboarding.

### Operator callbacks that must be implemented

- `POST /auth`: validate the player token and return player identity, currency and balance.
- `POST /bet`: process the bet and settlement event.
- `POST /cancelBet`: roll back a bet/settlement.

The OpenAPI document specifies idempotency by round ID for repeated bet callbacks. The same round must not debit/credit twice. Round IDs may exceed JavaScript's safe integer range; preserve them as strings or 64-bit integers, not floating-point numbers.

## Security and operational requirements

- The guide specifies a signed Key scheme and fixed UTC-4 date calculation. Implement only against the current official specification and test vectors supplied to the operator.
- Keep AgentKey and all credentials server-side in secrets; never put them in browser code, Git, or the public lobby.
- Treat each returned launch URL as short-lived and single-use; do not store or reuse it as a permanent game URL.
- Use the provider's sandbox first. Test auth, successful bet, duplicate bet, insufficient balance, timeout/retry, cancellation/rollback, and reconciliation before any production activation.
- The guide says production endpoints, production credentials and IP allowlisting are provided after testing.
- Confirm allowed countries, game distribution rights, commercial terms, and whether the full catalogue is available for the operator's market.

## Current project state

- Catalogue inventory: 276 IDs.
- Public trial-page fetch observations: 35; this does not establish gameplay.
- Canvas/Cocos container observations: IDs 794, 253, 259 and 297; this does not establish recoverable source packages.
- Original game packages recovered into this repository: 0.
- JILI/aggregator AgentId, AgentKey, API endpoints, and sandbox credentials: not present in this repository.
- No production API, wallet, Worker, D1, R2, or Sharika resources were changed.

## Next implementation gate

Do not code or deploy a live wallet/game launch integration until the project has confirmed operator authorization and received the correct current onboarding pack, test endpoint, AgentId/AgentKey, supported currency list, and permitted title list. Once supplied, build the server-side adapter and callback ledger on a separate staging environment, then reconcile it against provider reports.
