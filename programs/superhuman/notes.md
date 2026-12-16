# Superhuman (Grammarly / Coda / Superhuman Mail) — program notes

- **Platform:** HackerOne
- **Scope export date:** 2026-12-12 (raw files in `scope/`)
- **Last updated:** 2026-12-12

## Scope summary

### In scope — web (bounty eligible, max severity critical unless noted)
| Asset | Notes |
|---|---|
| `*.grammarly.com` | wildcard |
| `*.grammarly.io` | wildcard |
| `*.grammarlyaws.com` | wildcard |
| `superhuman.com` | apex |
| `*.superhuman.com` | wildcard — **third-party SaaS subdomains excluded** |
| `gateway.superhuman.com`, `id.superhuman.com`, `settings.superhuman.com`, `mail.superhuman.com`, `docs.superhuman.com` | listed explicitly |
| `coda.io`, `*.coda.io` | apex + wildcard |
| `coda.grammarly.com` | |
| `codacontent.io`, `codahosted.io` | apex only (not wildcards) |

### In scope — non-web (bounty eligible)
- Grammarly browser extensions (Chrome/Firefox/Edge/Safari) — **one bounty per bug across all browsers**
- Grammarly Desktop: Windows (C#), macOS (Swift)
- Grammarly mobile: `com.grammarly.keyboard` (iOS), `com.grammarly.android.keyboard` (Android; possible extra via Google Play SRP)
- Superhuman Go (AI assistant, 100+ app integrations)
- Superhuman Mail: Desktop app, Chrome extension, Android + iOS (`com.superhuman.mail`)
- Coda: Chrome extension (**max severity high**), iOS `io.coda`, Android `io.coda.codaapp`

### Capture the Flag ($100K)
- First to report the `$FLAG` in **Grammarly Classic** document `1198436185` owned by the program's CTF account (`user_id 1411519194`).
- This account is program-designated as a target, so reading its document via a vuln is explicitly authorized. It is the **only** non-owned account we may target.

### Out of scope (hard limits — do not touch)
- `status.coda.io`
- Third-party services and their subdomains:
  `send.grammarly.com`, `calendar.grammarly.com`, `support.grammarly.com`, `status.grammarly.com`, `brand.grammarly.com`, `partners.grammarly.com`, `events.grammarly.com`,
  `hello.superhuman.com`, `events.superhuman.com`, `engage.superhuman.com`, `help.superhuman.com`
- Issues on the Authorship / blackboard service
- **Any SaaS not controlled by Superhuman**, even if it sits on an in-scope wildcard. Before testing any wildcard subdomain, check its CNAME/headers for a third-party vendor (Zendesk, HubSpot, Statuspage, Marketo, etc.) and skip it if it's one.

## Rules of engagement (policy v. 2026-11-13, full text in `scope/policy-2026-12-12.md`)
- **Automated scanning:** not prohibited, but scanner output without manual validation is ineligible. No rate limits stated, so keep it gentle: low concurrency and nothing that could look like DoS ("overly large payloads / resource exhaustion in docs" is excluded).
- **No required header** is stated.
- **Test accounts.** Only accounts we own. Testing on real customer accounts can cut the bounty by up to 50%.
  - Coda: free plan only, at most 5 accounts, no fake payment data. The email must be `@wearehackerone.com` or contain `hackeronetester`.
  - Grammarly/Superhuman: `@wearehackerone.com`, or an email containing `hackeronetester`.
  - Superhuman Mail: Google or Outlook workspace only. The email must contain `hackeronetest` and the H1 username, e.g. `hackeronetest_<h1user>@gmail.com`.
  - No free upgrades. Don't open support tickets.
- **If we hit real user data:** stop, report, and purge local copies.
- One vulnerability per report unless a chain is needed for impact. Bugs with the same root cause are paid once.
- Never contact them out of band (support or email); that closes the report as N/A.
- Don't use leaked customer credentials. **Working leaked employee credentials do pay** when properly demonstrated.
- Former employees and contractors are ineligible for 6 months.
- Safe harbor: HackerOne Gold Standard.

## Payout tiers (use these to choose where to hunt)
| Product | Max |
|---|---|
| **Grammarly** | **$30k** |
| Superhuman (Mail/Go) | $13k |
| Superhuman Docs (Coda) | $3k |
| CTF: Grammarly **Classic doc** `1198436185` of the `h1_ctf` account | $100k |

The rule of thumb is to put time into Grammarly first. Coda bugs pay little unless they are critical.
The H1 CIA requirements are low on the wildcard web assets and high on the Grammarly mobile apps, so the same bug may score higher on mobile.

## Program-specific exclusions (beyond our default noise list)
- **`/api/oembedResolve` "SSRF"** (Coda, via Iframely): known, don't report.
- Third-party packs and agents built on Coda or Superhuman Go. Only first-party packs count.
- AI jailbreaks and prompt injection **without** security impact. Prompt injection that **leaks data or performs actions** across users or integrations in Superhuman Go is in play.
- Trial, promo, referral and credit abuse; paywall or feature-flag bypass without material impact; institutional access codes.
- CSV injection without demonstrated exfiltration; login/logout/unauthenticated CSRF.
- Non-production or demo environments unless sensitive data or production impact is shown.
- Outdated Grammarly software versions; outdated user agents; the desktop app's missing address bar.
- Open ports, banners, version disclosure; MITM and mixed content.

## Accounts we own (no credentials here; sessions live in gitignored `auth/`)
| # | Product | Email (redacted) | Policy naming | Session status |
|---|---|---|---|---|
| acct1 | Grammarly (free) | `hac***tester1.x***@proton.me` | OK (`hackeronetester`) | **Dead** as of 2026-12-15 (`user not found` / `authentication_error`). Probably logged out when acct2 logged in in the same browser. Needs re-capturing from a separate Firefox profile (acct2 was captured in the same browser, container `gqju…`). |
| acct2 | Grammarly (free) | `hac***tester2.x***@proton.me` | OK (`hackeronetester`) | **Valid** (verified 2026-12-16 via `GET auth.grammarly.com/v3/user/oranonymous`). Re-created to replace a non-compliant `hackeronetest2…@gmail.com` account, which is retired and not used for testing. |

## Recon status (2026-12-12)
- [x] Asset mapping: 1,848 names from CT logs (crt.sh + certspotter) → `recon/subdomains_ct.txt`
- [x] DNS via DoH → `recon/dns.json` (scope tag per host). 545 resolve in scope: 360 public IP (`recon/live_inscope.txt`), 185 private IP only (`recon/private_ip_hosts.txt`, which also serve as SSRF target names).
- [x] Third-party SaaS filter by CNAME (WorkOS, Pardot, Discourse, Zendesk, Marketo, Skilljar, Frontify, Flippingbook, Outreach, Headway, GreatQuestion, Anecdotes) marked `OOS:third-party-saas` in `dns.json`.
  - `auth.superhuman.com`, `admin.auth.superhuman.com` and `mcp.auth.mail.superhuman.com` are **WorkOS**: test only how Superhuman *uses* them, never WorkOS itself.
  - `authorship.grammarly.com` and `blackboard.*` are marked OOS (Authorship/blackboard exclusion).
- [x] HTTP probe (1 GET per host, concurrency 4) → `recon/http_probe.jsonl`. 117 hosts had no HTTPS listener (proxy 502 on CONNECT).
- [~] JS bundle mining: done for account-internal, smith.pplane, snapshots, faculty, settings.superhuman, mail.superhuman (loader only), go.superhuman and billing.mail (has **public source maps**). Routes are in `recon/js_routes.md`; bundles go to `recon/js/` (gitignored, re-fetch with `jsmine.py`). No secrets found; only a Stripe `pk_live` key, which is public by design. **app.grammarly.com editor ("denali")** is mined too. Logged-out visitors get a 301, but any path ending in `.js` or `.json` (e.g. `/manifest.json`) returns the editor HTML shell. Bundles come from `denali-static.grammarly.com/js/<hash>/<name>.js`; the 83 lazy chunks are listed in `runtime.js`. Still to do: the full mail.superhuman.com app, coda.io.
- [ ] Content discovery
- [ ] Auth/session mapping

### Notable hosts
- **Grammarly app/auth:** `app.grammarly.com`, `auth.grammarly.com`, `capi.grammarly.com` (WS), `capi-restricted.*`, `api.billing.grammarly.com`, `api.payments.grammarly.com`, `subscription.grammarly.com` (401), `redirect.grammarly.com`, `account.grammarly.com`
- **Superhuman:** `mail.superhuman.com`, `id.superhuman.com` → `superhuman.com/v1/mediator/initiate`, `settings.superhuman.com`, `billing.mail.superhuman.com`, `go.superhuman.com`, `notetaker.superhuman.com`, `api.superhuman.com`, `capi.superhuman.com`, `sso.superhuman.com` (nginx; Okta-style `/app/UserHome`, to be identified), `metabase.admin.superhuman.com` (behind Google OAuth, even on `/api/*`)
- **Coda:** `coda.io`, `staging.coda.io`, `head.coda.io`, `acme.coda.io`, `palantir.coda.io` (enterprise-tenant hosts), `apple.coda.io` → `/signin/sso`, `adhoc.coda.io` (openresty, empty)
- **Internal SPAs served from public S3 or CloudFront without auth** (JS-mining targets): `account-internal.grammarly.io`, `smith.pplane.grammarly.io` ("Smith pipeline"), `snapshots.grammarly.io`, `faculty.superhuman.com`, `lti-integration.grammarly.com`, `business-tour.grammarly.com`, `samples(-test).extension.grammarlyaws.com`
- **Internal tools behind Okta:** `gram-gpt.grammarly.io`, `nx.*`, `onsite.grammarly.io`, `prod-wdautomation.grammarlyaws.com`, `webapp.aspect-workflows.grammarly.io`
- `opsb.prod-ei-automations.grammarlyaws.com`: self-hosted **1Password SCIM bridge** UI (a third-party product, so its bugs are OOS; only Grammarly misconfiguration would count)
- `designsystem.grammarly.io` → redirects to `superhuman-origin.io`, which is **not in scope; do not touch**

## Leads (unconfirmed)
- **casa-bonita (prodsec internal API)** `prod-casa-bonita-gp.prod-prodsec.grammarlyaws.com` (+ `qa-…qa-prodsec`): FastAPI app, "Telemetry API" behind AI security-review agents (wintermute/colin/legba/armitage/case). Public `/openapi.json` (93 ops), `/docs`, `/auth/config` (Okta client id). The UI is gated client-side only, but the **API enforces auth** (`GET /events/types` → 401). Only `/*/health` is unauthenticated. The spec alone is info disclosure (not reportable).
- **Superhuman Go `POST /internalAppApi/packs/discoverMcpOAuth`** (on `Xn.codaApiUrl`, a coda.io backend). It takes a user-supplied MCP server URL, and the server fetches it to discover OAuth metadata (`discoveredOAuth.registrationEndpoint` comes back to the client). **Strong SSRF candidate** with a partial read reflected in the response. Related: `createMcpAgent`, `mcpAppCallTool`, `mcpAppReadResource`, `executeAgentPreview`. **Needs an authenticated Go account.** Plan: point it at a URL we control (needs an out-of-band listener), then at internal names (`recon/private_ip_hosts.txt`), then `169.254.169.254`. Stop at a non-secret proof (e.g. `instance-id`) and never read credentials. Note the separate `/api/oembedResolve` Iframely SSRF is excluded; this one isn't.
- **settings.superhuman.com admin API**: `/v2/organizations/{organizationId}/users/{userId}/settings`, `/groups/{groupId}/settings`, `/agents/{agentId}/settings` and `/admin/provisioning`. Cross-org IDOR candidate; **needs two orgs we own**.

- **dox document API** (for the CTF and IDOR): `GET /documents/{id}/metadata`, `GET /documents/{id}/download?format=`, `POST /documents/{id}/restore`, `/documents/{id}/ws` (WebSocket), `/docs/:docId`, `/folders/:folderId`. The CTF doc is `1198436185`. Test each read path cross-account with our two accounts first, then against the CTF doc.

## Test artifacts we created (clean up at the end)
- acct2 document `3013156479` "bbtest-report-1" (kept for the cross-account tests). Files sent to `/docproc/extract` are not stored as documents.

## Recon notes
- **How to call the dox API:** it needs `X-Client-Type: DENALI_EDITOR`, `X-API-Version: 1`, `Origin: https://app.grammarly.com`, plus a `csrf-token` cookie with a matching `X-CSRF-Token` header. The CSRF check is a plain double-submit that isn't tied to the session (any matching pair passes), which is normal and not reportable on its own. `filterDocs` takes `not_deleted` (or omit it). Error messages tell you which piece is missing: `unknown client type`, then `csrf token mismatch`, then `user not found` (bad or anonymous `grauth`).
- **Who am I:** `GET https://auth.grammarly.com/v3/user/oranonymous?app=denali_editor` returns id, email and plan for the session (`anonymous:true` when logged out).
- Grammarly also gives logged-out visitors a `grauth` cookie, so a copied `grauth` can be an anonymous session.
- **`gateway.ppgr.io` is NOT in scope** (used by the editor for snippets/brand-tones, probably preprod). Do not test it.
- The editor embeds a Sumo Logic HTTP-collector URL (`sumoUrl`). It is write-only log ingestion, embedded on purpose. Not reportable.

## Findings (confirmed)

## Dead ends (don't retry)
- **dox `POST /documents/{id}/report` HTML→PDF SSRF** (2026-12-16, acct2, own doc `3013156479`, log `logs/dox_tests_2026-12-16.log`). Needs `Accept: application/pdf`. The renderer is HeadlessChrome 158 (Skia PDF), origin `https://docproc.internal/` (leaked via `<span class=url>` in `header_template`; info only). **JS is disabled** (body and templates). **Every sub-request is aborted**: `<iframe>`, `<img>`, CSS `url()` and `<object>` to `data:`, public in-scope URLs, `file:///`, `169.254.169.254`, and even same-origin `docproc.internal` paths. `<meta refresh>` navigates, but the target is blocked too (blank page). Nothing leaves the box, so an out-of-band listener wouldn't help.
- **dox `POST /docproc/extract` XXE** (same day/log). Plain `.txt`/`.docx`/`.odt` extract fine and echo their text. **Any DOCTYPE, even a harmless internal entity, is rejected with `bad_format`** in both DOCX and ODT, so DTDs are blocked before parsing.
- **irbis.grammarly.com Greenhouse proxy** `/api/greenhouse/call/*` (2026-12-12, `logs/irbis_greenhouse.log`). The ALB returns 403 for GET, HEAD, OPTIONS **and POST** (empty `{}` body, user-approved), and for every path-normalization variant. Other `/api/*` paths reach the app, so the route is blocked at the edge on purpose.
- **casa-bonita JWT forgery** (2026-12-12, prod + QA, read-only `GET /events/types`, log `logs/casa-bonita_jwt_tests.jsonl`). Tested garbage, `alg=none`/`None`/`NONE`, HS256 with an empty key or the client_id, RS256 with no or bogus signature, and a real `kid` from both Okta JWKS (org + `default`) with none, HS256 key confusion (SPKI/PKCS1 PEM, with and without trailing newline) and bogus RS256. **All 401.** The API trusts only the `default` authorization server's JWKS, allows only RS256, and verifies signatures. The only remaining path needs a real employee Okta token, so it is not reachable for us.
