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

## Open decisions / asks to user
1. How are live requests sent? (user's Burp w/ residential IP + auth session, or a clean-IP box I drive?)
2. OK to pull Dyson Link Android APK (`com.dyson.mobile.android`) for static analysis? (no live traffic to Dyson)
3. Provide 2 user-owned accounts for IDOR/cross-user testing when we reach that stage.
