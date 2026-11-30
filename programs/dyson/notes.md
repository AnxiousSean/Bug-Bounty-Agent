# Dyson — per-program notes & working memory

_Updated: 2026-11-30 (initial recon)_

## Engagement constraint (READ FIRST)
- Dyson = behind Cloudflare bot management. Sandbox datacenter IP → hard 403 on first hit.
- **Cannot reliably send live requests (incl. replaying captures) from this container.**
- Live traffic must come from a clean residential IP (user's Burp + authenticated session).
- My lane: passive recon, endpoint mining (Wayback/CT), static mobile-app analysis, PoC-crafting.
- DO NOT spoof browser fingerprints to beat the WAF (evasion / out of bounds; harness blocks it too).

## Passive recon done
- Source: crt.sh CT logs for %.dyson.com / %.cp.dyson.com / %.dysoncanada.ca → 700 unique names.
- Sorted into recon/tier1_in_scope_cp.txt, tier2_other_dyson_owned.txt, tier3_nonprod_confirm.txt.
- NOT yet done: Wayback/OTX URL+JS mining, DNS resolution/live-host status (blocked by IP), APK static analysis.

## Scope tiers
- **Tier 1 — unambiguously in scope** (`*.cp.dyson.com` prod, matches the wildcard): 30 hosts.
- **Tier 2 — Dyson-owned `*.dyson.com`, covered only by "Other Dyson Assets" catch-all**: confirm
  with program if a finding lands, but clearly Dyson property. 56 hosts.
- **Tier 3 — non-prod/dev/staging zones** (`cpdevNNN`, `cpci`, `cpuat`, `cpstage`, `cptoolsdev`…):
  NOT under the `*.cp.dyson.com` wildcard. 283 hosts. **Confirm before any active testing.**

## Priority targets by impact (top-down)

### Account takeover / auth bypass (impact #2)
- `auth.cp.dyson.com`, `auth.dyson.com` — connected-products + central auth.
- `id.dyson.com`, `api.id.dyson.com`, `identity-hub.dyson.com` — identity provider / SSO hub.
- `api-alexa-login.dyson.com` — Alexa account-linking OAuth (classic ATO via redirect_uri/token leak).
- OAuth / SSO flows: hunt open redirect in redirect_uri, token leakage, state fixation, account-link abuse.

### Mass PII (impact #4 — prioritize, often easier than RCE)
- `appapi.cp.dyson.com`, `appapigw.cp.dyson.com`, `cfappapi.cp.dyson.com`, `api.cp.dyson.com` — app API.
  Device registrations tie a user (email/name/address) to devices → IDOR on user/device IDs = mass PII.
- `linkapp-api.dyson.com`, `linkserver-api.dyson.com` — Dyson Link app backend.
- `registration.dyson.com`, `api.registration.dyson.com`, `gwr.registration.dyson.com` — product registration (PII).
- `api.dyson.*` regional e-commerce — order/account data.

### IDOR / broken access control (impact #6)
- Any numeric/UUID device IDs, order IDs, registration IDs across the app/registration APIs.
- `b2b.cp.dyson.com`, `partnerapi.cp.dyson.com`, `interapi.cp.dyson.com` — partner/B2B (often weaker authz).
- `console.cp.dyson.com`, `connected-cloud-cms.cp.dyson.com`, `mobile-admin.dyson.com`,
  `adminservice.dyson.com`, `admin.sa.dyson.com` — admin surfaces (authn + authz checks).

### SSRF (impact #3)
- `matter-provisioning.cp.dyson.com`, `qr.cp.dyson.com`/`nfc.cp.dyson.com` (provisioning flows that
  fetch URLs), `resolvebackend.cp.dyson.com`/`resolve-api.*` (URL resolver = SSRF-shaped by name),
  `snow-gateway.dyson.com` (ServiceNow gateway).

### IoT / firmware (hardware asset)
- `ota.c3.cp.dyson.com` (OTA firmware), `servicetool.c3.cp.dyson.com`, `srg.c3.cp.dyson.com`,
  `gwr.cp.dyson.com`/`connectedgwr.dyson.com` — device gateway.

### GitHub leaks (separate in-scope asset class)
- Search GitHub for leaked Dyson creds / internal hostnames / API keys referencing cp.dyson.com etc.

## APK static analysis — DONE (see recon/apk-static-analysis.md)
- MyDyson v6.4.26460, native Kotlin/Java, config-driven. SHA256 32aad40b...15be8bc.
- Confirmed prod base URLs: appapi.cp.dyson.com (main API), api.dyson.com (leap),
  resolvecontent.cp.dyson.com (resolver), linkapp-api.dyson.com (support).
- 75 resolved API routes -> recon/apk-endpoints-resolved.txt. Raw configs -> recon/apk-config/.
- OAuth/OIDC at auth.cp.dyson.com (/connect/authorize, /oauth2redirect) + Alexa link callback.
- Auth API: /v3/userregistration/{authenticate,register,mobile/verify,email/auth},
  /v1/userregistration/{passwordreset,ownership}.
- IDOR goldmine: nearly all data routes are /devices/{serial}/... incl. robot clean-maps
  (/v1/mapvisualizer/devices/%s/map/%s = home floor plan). Serial space is structured (model prefix).
- No hardcoded secrets in DEX. Owner-scoped checks exist in UI strings (confirm API enforces them).
- Blocked: DEX decompile (harness blocked downloaded-jar execution) -> need user OK on a tool, or
  confirm $plugin_domain$ + ownership logic via live request later.

## Top-5 things for user's Burp (clean IP), in order
1. auth.cp.dyson.com /connect/authorize — redirect_uri validation + PKCE enforcement (ATO).
2. IDOR read: GET /v1/mapvisualizer/devices/{serial}/map/{mapId} across 2 owned accounts (mass PII).
3. /v1/userregistration/ownership — device claim-by-serial without possession (device takeover).
4. /v1/userregistration/mobile/verify — OTP attempt-limit / brute force.
5. resolvecontent.cp.dyson.com + /v1/environment/location/search?text= — SSRF.

## Open decisions / asks to user
1. How are live requests sent? (user's Burp w/ residential IP + auth session, or a clean-IP box I drive?)
2. OK to pull Dyson Link Android APK (`com.dyson.mobile.android`) for static analysis? (no live traffic to Dyson)
3. Provide 2 user-owned accounts for IDOR/cross-user testing when we reach that stage.

## Web vs app auth split (2026-11-30, from live capture)
- WEB login (www.dyson.com) uses a SEPARATE SSO stack, NOT the app's IdentityServer:
  POST https://api.dyson.com/apiman-gateway/dyson/sso-authentication/1.0/<market>/authenticateSSOUser
  (api.dyson.com = IN SCOPE). apiman-gateway => enumerable /apiman-gateway/dyson/<service>/<version>/...
  Known services so far: sso-authentication/1.0, machines/1.0 (from APK productCodeURL).
- CORS on that endpoint is origin-scoped to https://www.dyson.com (+credentials) => NOT a CORS bug.
- Web session cookie domain: .prd.leap.dyson.cloud (Dyson cloud infra; *.dyson.cloud not explicitly
  listed -> Other Dyson Assets catch-all). Also __cf_bm (Cloudflare bot mgmt) on dyson.com.
- CONSEQUENCE: OAuth redirect_uri test (auth.cp.dyson.com/connect/authorize) is APP-ONLY; needs the
  app's server-issued client_id -> requires proxying the MyDyson app. Web won't reach that IdP.
- NEW lead: web account-auth + the leap apiman-gateway on api.dyson.com are fully browser-capturable
  (no app/pinning) -> good IDOR/auth/mass-PII hunting ground without robots.
