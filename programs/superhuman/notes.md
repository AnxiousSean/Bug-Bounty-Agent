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

## Accounts we own (no credentials here)
- (none yet)

## Recon status
- [ ] Asset mapping (subdomain enum across 6 roots)
- [ ] Third-party SaaS filtering of wildcard subdomains
- [ ] Live-host probing
- [ ] JS bundle mining (priority: mail.superhuman.com, coda.io, app.grammarly.com, gateway/id/settings.superhuman.com)
- [ ] Content discovery
- [ ] Auth/session mapping (Superhuman ID ↔ Grammarly ↔ Coda account linkage looks like a promising ATO surface)

## Leads (unconfirmed)

## Findings (confirmed)

## Dead ends (don't retry)
