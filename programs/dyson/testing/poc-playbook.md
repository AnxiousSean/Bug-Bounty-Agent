# Dyson — Validation Playbook (run from a clean IP / your Burp)

> Both tests below. All requests here are **read-only / non-destructive** (GET, or an
> `/authorize` probe that only ever reaches a login page). Do NOT run the ownership-claim,
> cart-delete, or `removeMachine` routes — those are state-changing and need explicit sign-off.
> Redact real PII (emails, addresses, map data) in anything we keep. Use ONLY accounts you own.

Source of all values: MyDyson 6.4.26460 static analysis (`../recon/apk-static-analysis.md`).
Auth header the app uses for the connected-products API: **`X-Dyson-App-Auth: <token>`**
(fallback to try if 401: `Authorization: Bearer <token>`).

---

## TEST 1 — OAuth `redirect_uri` validation @ `auth.cp.dyson.com`  (no login needed)

### 1a. Pull the server config (confirms endpoints, scopes, PKCE, real client behavior)
```bash
curl -s https://auth.cp.dyson.com/.well-known/openid-configuration | jq .
```
Record: `authorization_endpoint`, `scopes_supported`, `response_types_supported`,
`code_challenge_methods_supported`. (Paste the JSON back to me.)

### 1b. Capture ONE real authorize request from the app (gives the true client_id + scope)
In Burp, with the MyDyson app proxied, tap **Sign in** and grab the request to
`GET https://auth.cp.dyson.com/connect/authorize?...`. Note `client_id`, `scope`,
`redirect_uri`, `code_challenge*`, `state`. (Candidate client_id from the APK: `dyson_link` —
confirm against the real request.) The registered redirect is `https://auth.cp.dyson.com/oauth2redirect`
and the custom scheme `com.dyson.mobile.android`; a separate `signup_redirect_uri` param also exists.

### 1c. redirect_uri tamper matrix (Burp Repeater)
Start from the captured request; keep `client_id`/`code_challenge` valid; swap only `redirect_uri`
(URL-encode each). Baseline first:

| # | `redirect_uri` value | expected (secure) | bug if… |
|---|---|---|---|
| B | `https://auth.cp.dyson.com/oauth2redirect` (registered) | 200 login page / 302 to it | — (baseline) |
| 1 | `https://evil.example.com/cb` | `error=invalid_request` / `INVALID_REDIRECT_URI` | 302 to evil.example.com (±`code`) |
| 2 | `https://auth.cp.dyson.com.evil.example.com/cb` | reject | 302 to attacker host |
| 3 | `https://evil.example.com\@auth.cp.dyson.com/oauth2redirect` | reject | parser confusion → evil |
| 4 | `https://auth.cp.dyson.com/oauth2redirect/../../evil` | reject | path-traversal accepted |
| 5 | `https://auth.cp.dyson.com@evil.example.com/cb` | reject | userinfo trick → evil |
| 6 | `https://auth.cp.dyson.com/oauth2redirect.evil.example.com` | reject | suffix match |
| 7 | duplicate param: `redirect_uri=<registered>&redirect_uri=https://evil.example.com/cb` | reject | param-pollution picks evil |
| 8 | subpath: `https://auth.cp.dyson.com/oauth2redirect/anything` | reject unless prefix-match intended | open path |
| 9 | `response_type=token` (implicit) + registered uri | `unsupported_response_type` | token issued in `#fragment` |
| 10| `response_type=id_token token` (hybrid) | reject | token/id_token leaked to redirect |

**PASS/FAIL:** Secure = every non-registered `redirect_uri` yields an error and NEVER a 302 whose
`Location` host is attacker-controlled. **Bug** = any 302 to an attacker host (esp. carrying `code`,
`token`, or `id_token`) → OAuth auth-code/token leak → account takeover. PKCE being enforced lowers
severity of a bare code leak, but an open redirect on the authorize endpoint is still reportable,
and an accepted implicit/hybrid `response_type` leaks live tokens regardless of PKCE.

For each row, paste me: HTTP status + the full `Location` response header (and any error body).

---

## TEST 2 — Clean-map IDOR @ `appapi.cp.dyson.com`  (read-only; needs 2 owned accounts)

Accounts **A** and **B** are both yours, each with a registered robot and a saved map.
Get each account's token (the `X-Dyson-App-Auth` value) from Burp after login.

### 2a. As A, list A's own maps/devices (baseline, establishes IDs)
```
GET /v1/app/persistent-map-metadata HTTP/2
Host: appapi.cp.dyson.com
X-Dyson-App-Auth: <TOKEN_A>
```
Also useful: `GET /v1/provisioningservice/devices/<A_SERIAL>` (device info),
`GET /v1/mapvisualizer/devices/<A_SERIAL>/map/<A_MAPID>` → confirm A can read A's map (→200).
Record `A_SERIAL`, `A_MAPID`. Repeat logged in as **B** → record `B_SERIAL`, `B_MAPID`.

### 2b. The IDOR: A's token, B's device
```
GET /v1/mapvisualizer/devices/<B_SERIAL>/map/<B_MAPID> HTTP/2
Host: appapi.cp.dyson.com
X-Dyson-App-Auth: <TOKEN_A>
```
Repeat for the other sensitive reads with A's token + B's serial:
```
GET /v1/app/persistent-map-metadata            (then B's map path)
GET /v1/assets/devices/<B_SERIAL>/cleanhistory?culture=en-GB
GET /v1/environment/devices/<B_SERIAL>/data?language=en
GET /v1/telemetry/device/<B_SERIAL>/logs
GET /v1/provisioningservice/devices/<B_SERIAL>
```

**PASS/FAIL:** Secure = `401/403/404` (A cannot read B's device). **Bug** = `200` returning B's
map/clean-history/location/telemetry → cross-user data access. The robot map is a **floor plan of
B's home** → critical mass-PII if it generalizes.

### 2c. Scale assessment (do NOT exploit strangers)
If 2b returns B's data, assess whether `serial` is guessable: compare `A_SERIAL` vs `B_SERIAL`
structure (the app's `productCodeURL .../serialprefix/<prefix>` implies `<model-prefix>-<region>-<seq>`).
If serials look sequential/structured, that's the mass-scale argument — **state it, don't prove it by
hitting serials you don't own.** Evidence = A reading B (both yours). Report conservatively.

For each 2b request, paste me: HTTP status + whether the body is B's data (redact the actual map/PII).

---

## What I need from you to move
- **Test 1:** the `openid-configuration` JSON (1a) + one real `/connect/authorize` request (1b), then
  the status+`Location` for each tamper row — OR just run 1a/1b and hand me the authorize request and
  I'll give you the exact 10 Repeater lines pre-filled.
- **Test 2:** tokens for your two accounts (A,B) + their serials/mapIds — OR run 2a/2b yourself and
  paste the redacted status+body summary.
- **Or:** set up Claude desktop + Remote Control sharing a folder, and I'll run 1a–1c myself from your
  IP (Test 1 needs no creds); Test 2 still needs your two account tokens.
