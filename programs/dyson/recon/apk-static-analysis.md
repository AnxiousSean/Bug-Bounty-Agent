# MyDyson Android — Static Analysis

**App:** MyDyson (Dyson Link) · pkg `com.dyson.mobile.android` · v6.4.26460 (versionCode 35380)
**Source:** APKPure CDN (`d.apkpure.net` → `data.winudf.com`), 118,026,138 bytes
**SHA256:** `32aad40b28d8fcf2b4d1e880b5378ee77347defe421cf76b012839c4d15be8bc`
**Framework:** native Kotlin/Java (5 DEX, okhttp3). No React Native / Flutter.
**Analysis:** static only — zero live traffic to Dyson. Config-driven app; endpoints live in
`assets/config/<env>/`. Manifest decoded with a local pure-python AXML parser.

> In-scope: `appapi.cp.dyson.com`, `resolvecontent.cp.dyson.com`, `api.dyson.com`, `www.dyson.com`
> are all covered (`*.cp.dyson.com` wildcard + listed `api.dyson.com`/`www.dyson.com`).
> `linkapp-api.dyson.com` = Dyson-owned (Other Dyson Assets catch-all).

## Production domain config (`assets/config/production/domains/domainConfig.json`)
| token | host | in-scope |
|---|---|---|
| `domain` / `$token_domain$` / `$plugin_domain$`¹ | `https://appapi.cp.dyson.com` | ✅ wildcard |
| `leapApiDomain` / `$token_leapApiDomain$` | `https://api.dyson.com` | ✅ listed |
| `supportDomain` / `$token_supportDomain$` | `https://linkapp-api.dyson.com` | catch-all |
| `websiteDomain` | `https://www.dyson.com` | ✅ listed |
| `resolveDomain` | `https://resolvecontent.cp.dyson.com` | ✅ wildcard |

¹ `$plugin_domain$` (used by the auth/login + notifier endpoints) is resolved at runtime via the
same token mechanism; mapping to `appapi.cp.dyson.com` is **assumed — confirm** with a live request
or by decompiling the config resolver. The other envs (`development`, `uat`, `staging`,
`preproduction`, `integration`) exist on the non-prod `cpXXX.dyson.com` zones (Tier 3 — confirm).

Full resolved route list: `recon/apk-endpoints-resolved.txt` (75 routes). Raw configs preserved
under `recon/apk-config/`.

---

## Priority attack surface (by impact)

### 1. Account takeover / OAuth (impact #2) — `auth.cp.dyson.com`
From the manifest App Links (`AppLinkEntryActivity`, exported):
- Host `auth.cp.dyson.com`, paths `/connect/authorize` and `/oauth2redirect`
  → OAuth2/OIDC server (the `/connect/*` convention = Duende/IdentityServer).
- `pathPrefix="/callback/alexa/prod/link"` → **Alexa account-linking** callback (ties to the
  Tier-2 host `api-alexa-login.dyson.com`).
- Redirect targets registered by the app: `https://auth.cp.dyson.com/oauth2redirect` + custom
  scheme `com.dyson.mobile.android`.
- **Tests (run from clean IP / your Burp):** redirect_uri validation on `/connect/authorize`
  (open redirect → auth-code theft); PKCE presence/enforcement for the mobile client (code
  interception via the custom-scheme redirect); `state` handling (CSRF/fixation); Alexa link
  callback abuse / code reuse; mix-up between web redirect and custom-scheme redirect.

### 2. Auth / registration API (impact #2) — `$plugin_domain$` (likely `appapi.cp.dyson.com`)
| purpose | route |
|---|---|
| authenticate | `POST /v3/userregistration/authenticate` |
| register | `POST /v3/userregistration/register` |
| mobile auth | `/v3/userregistration/mobile/auth` |
| **OTP verify** | `/v3/userregistration/mobile/verify` |
| email auth | `/v3/userregistration/email/auth` |
| **password reset** | `/v1/userregistration/passwordreset` |
| **device ownership** | `/v1/userregistration/ownership` |
- **Tests:** OTP brute-force / lack of attempt-limit on `/mobile/verify`; password-reset token
  predictability / host-header poisoning / user-enumeration; **`/ownership`** — can a device be
  claimed by serial without proving physical possession? (→ device takeover + owner data).

### 3. Mass PII / IDOR (impact #4/#6) — `appapi.cp.dyson.com`
Almost every data route is keyed by a **device identifier** (`/devices/{serial}/…`). If authz is
request-token-scoped rather than owner-scoped, iterating/guessing serials = cross-user data.
High-sensitivity reads to test first (read-only, non-destructive):
- `GET /v1/mapvisualizer/devices/{serial}/map/{mapId}` — **robot clean-map = floor plan of a home**
- `GET /v1/app/persistent-maps` + `persistent-map-metadata` (robot maps)
- `GET /v1/assets/devices/{serial}/cleanhistory`
- `GET /v1/environment/devices/{serial}/data` · `/location`
- `GET /v1/messageprocessor/devices/{serial}/environmentdata/daily|weekly`
- `GET /v1/telemetry/device/{serial}/logs|timesync|sessions`
- `GET /v1/provisioningservice/devices/{serial}` (machine info)
- `GET /v1/notifier/applications/{appId}/permissions`
- Device serials follow a model-prefix pattern (`productCodeURL … /serialprefix/{prefix}`), so the
  ID space is *structured*, not random → good IDOR candidate.
- **Need 2 user-owned accounts + 2 registered devices to prove cross-user cleanly (do NOT touch
  a stranger's serial to "confirm").**

### 4. SSRF (impact #3)
- `resolveDomain = resolvecontent.cp.dyson.com` — a content *resolver* (SSRF-shaped by design).
- `GET /v1/environment/location/search?text={text}` + `/availabilitystate?key={key}` — geocoding
  proxy; test for SSRF / injection in the upstream fetch.

### 5. Business logic / financial (impact #8) — purchasing
- `POST /v1/purchasing/cart/{cartId}/update|delete`, `/paypal/authorise` — cart IDOR (act on
  another user's cart id), price/quantity tampering, currency/market mismatch.
- `GET /v1/address-search/search?query=` + `/format?id=` — address lookup (injection / enumeration).

### 6. State-changing routes — **do NOT fire without explicit user go-ahead**
- `DELETE`-style `removeMachineURL /v1/provisioningservice/manifest/{serial}` (unregisters a device)
- cart `delete`, OTA pending-release, schedule writes, `/ownership` claims.
These are destructive/irreversible → describe + confirm before any such request (per safety rules).

---

## Client-side surface (manifest)
- **Exported, attacker-reachable:** `applink.AppLinkEntryActivity` (all the deeplinks above),
  `launch.LaunchActivity`, BLE/companion receivers (`DeviceInRangeCompanionDeviceService`,
  `BluetoothConnectedBroadcastReceiver`), PayPal/Braintree deeplink activities (SDK).
- **Deeplink hosts (prod):** `auth.cp.dyson.com`, `nfc.cp.dyson.com`, `qr.cp.dyson.com`,
  `product.cp.dyson.com` — path prefixes `/add/ /product/ /share/ /support/ /recipe/ /appstore/`.
  Test `AppLinkEntryActivity` for unvalidated host/param → open redirect / forced OAuth navigation.
- **Permissions:** FINE/COARSE/BACKGROUND location, BLUETOOTH*, CAMERA — BLE provisioning +
  camera (QR onboarding) are local attack surface for the hardware asset.

## Secrets
- **No hardcoded high-entropy secrets** (AWS/Google/Stripe/JWT/Slack patterns) found in DEX strings.
  `clientId`/`apiKey` hits are PayPal/Google SDK scaffolding. Resources contain a PayPal checkout
  client-id placeholder (not a Dyson secret). Good hygiene; revisit if we decompile for native/.so.

## Access-control signal (useful for IDOR framing)
- Resource strings show owner-scoped checks exist ("age adjust is only available to this light's
  **owner**"; map verify/zone flows gated to owner) → confirms an ownership model is enforced
  *somewhere*; the question is whether the **API** enforces it per-object or only the UI hides it.

## Not yet done
- DEX decompilation (jadx/apktool blocked by the harness as downloaded-binary execution) — would
  confirm `$plugin_domain$` mapping, auth header construction, and the ownership/claim logic.
  Options: ask user to approve a tool, or analyze specific methods via `strings`/baksmali-lite.
- Live confirmation of any endpoint (needs clean-IP / Burp).
