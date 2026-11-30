# auth.cp.dyson.com — OAuth/OIDC analysis (from live discovery doc)

Server: **Duende/IdentityServer** (the `/connect/*` endpoint set). Evidence:
`testing/evidence/openid-configuration.json` (fetched from a clean IP, 2026-11-30).

## High-value angles the discovery doc opened up (ranked)

### 1. Implicit/hybrid flows are globally enabled → token leak bypasses PKCE
`response_types_supported` includes `token`, `id_token token`, `code token`, `code id_token token`,
and `response_modes_supported` includes `fragment`. If **any** reachable client allows a
token-returning response_type AND its `redirect_uri` validation is loose, an attacker gets a live
`access_token`/`id_token` in the redirect fragment — **PKCE (S256 on the app) does not protect this
path at all**. `prompt=none` is also supported → silent token re-issue if a session cookie exists.
→ The redirect_uri tamper matrix (poc-playbook Test 1) becomes *critical* severity if rows 9/10
  (`response_type=token` / hybrid) are accepted for the real client.

### 2. Social-login token-exchange grants → classic ATO if aud/iss unchecked
Custom grants `urn:dyson:google_id_token` and `urn:dyson:apple_id_token` exchange a Google/Apple
`id_token` for Dyson tokens. **Test whether the server validates the `aud` (and `iss`) of the
incoming id_token.** If it accepts a Google id_token minted for a *different* OAuth client, anyone
can forge identity for an arbitrary Dyson account that uses social login → full ATO. Also
`urn:dyson:linking_otp` (OTP-based linking grant — check OTP binding/brute-force).

### 3. `dyson_e2e_tests` grant exposed on PRODUCTION
A grant type literally named end-to-end-tests is advertised on the prod authz server. Investigate
what it requires (likely a client + secret). If it accepts test/weak credentials or issues tokens
for arbitrary subjects, it's an auth bypass. Treat carefully — probe, don't brute force.

### 4. `mcs:*` device scopes tie to device takeover
`mcs:transfer`, `mcs:delete`, `mcs:write` (MCS = Machine Cloud Service). `mcs:transfer` =
move a device between accounts; combined with the `/v1/userregistration/ownership` endpoint and the
`dyson_serial` identity claim, this is the device-ownership-takeover chain. Scope/authorization
checks on transfer+delete are the thing to test (needs owned accounts + device).

### 5. Request-object (JAR) with HS256 allowed → possible algorithm confusion
`request_parameter_supported: true` and `request_object_signing_alg_values_supported` includes
`HS256/HS384/HS512` (symmetric) alongside RS/ES. If the server verifies an HS256-signed `request`
object using a known/public key as the HMAC secret, that's signature-confusion → forged request
objects. Advanced; park until the basics are confirmed.

### 6. Minor: PKCE `plain` allowed
`code_challenge_methods_supported` includes `plain` → a client/attacker can downgrade PKCE to a
no-op (`code_challenge=code_verifier`). Weakness, not standalone impact.

## Blocker to run Test 1 live: need the real `client_id`
The authorize endpoint validates `client_id` before `redirect_uri`, so we need a valid one.
- Best: capture one real `GET /connect/authorize?...` from the app's sign-in (Burp) → gives
  `client_id`, allowed `scope`, `response_type`, registered `redirect_uri`.
- Or discover by probing candidates (`dyson_link`, `my_dyson`, `mydyson`, `dyson-link`) against
  `/connect/authorize` and reading the error (unknown client vs invalid redirect_uri).
APK candidates: `dyson_link` (literal), `my_dyson` (matches the `my_dyson` grant type).

## Test queue once client_id is known (all from clean IP)
1. redirect_uri tamper matrix with real client_id (poc-playbook Test 1 rows 1–8).
2. response_type=token / hybrid acceptance for that client (rows 9–10) → token leak.
3. Social id_token exchange aud/iss validation (needs a Google/Apple id_token sample).
4. Enumerate `dyson_e2e_tests` grant requirements at /connect/token.

## Additional auth/authorization endpoints discovered in DEX (2026-11-30)
Base likely `appapi.cp.dyson.com` unless noted. To be confirmed live.
- `/v1/applinking/alexa/authorize` — Alexa account-linking authorize (pairs with `alexa` scope + `/callback/alexa/prod/link` deeplink)
- `/v2/authorize/iot-credentials` — IoT credential issuance (device cred minting — authz?)
- `/v1/ai-assistant/auth/code` — AI assistant auth-code (pairs with `agentic-ai-public` scope)
- `/v1/authorization/unauthenticated/persistedToken` — **UNAUTHENTICATED token endpoint — investigate first**
- `/v1/authorization/authenticated/accessToken`, `/v1/authorization/renewToken`
- `/v1/auth/migrate`, `/v1/auth/revoke`
- `/v1/oauth2/token` — app-side token endpoint (distinct from IdentityServer `/connect/token`)
- `/v1/mfsauth/user/generate-challenge`, `/v1/mfsauth/user/token/token_to_code`, `/v1/mfsauth/user/verify-credential` — passwordless/MFA ("token_to_code" exchange worth probing)
- `/v3/userregistration/email/verify`, `/v3/userregistration/email/userstatus` — **user-enumeration candidates**
- `/v1/device/client-metadata`, `/v1/embedded-service-config` (Salesforce chat config)

## Client_id status
Server-issued via an "auth discover" response; not a static literal; `CLIENT_ID_PREFIX` built at
runtime. Blind-guessing 6 candidates against `/connect/authorize` all returned `unauthorized_client`
(decoded from the IdentityServer error page). => must capture one real `/connect/authorize` from a
live login (web or app) to get a valid client_id + its registered redirect_uri + scope + response_type.
