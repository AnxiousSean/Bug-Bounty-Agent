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
- First to report the `$FLAG` in document `1198436185` owned by the program's CTF account (`user_id 1411519194`).
- This account is program-designated as a target, so reading its document via a vuln is explicitly authorized. It is the **only** non-owned account we may target.

### Out of scope (hard limits — do not touch)
- `status.coda.io`
- Third-party services and their subdomains:
  `send.grammarly.com`, `calendar.grammarly.com`, `support.grammarly.com`, `status.grammarly.com`, `brand.grammarly.com`, `partners.grammarly.com`, `events.grammarly.com`,
  `hello.superhuman.com`, `events.superhuman.com`, `engage.superhuman.com`, `help.superhuman.com`
- Issues on the Authorship / blackboard service
- **Any SaaS not controlled by Superhuman**, even if it sits on an in-scope wildcard. Before testing any wildcard subdomain, check its CNAME/headers for a third-party vendor (Zendesk, HubSpot, Statuspage, Marketo, etc.) and skip it if it's one.

## Rules of engagement
**Not yet captured.** We only have the scope export, not the policy text. Still needed from the H1 policy page:
- Automated scanning allowed? Rate limits?
- Required header (e.g. `X-HackerOne: <handle>`) or test-account email convention (e.g. `@wearehackerone.com`)?
- Exclusions list / non-qualifying vulns specific to this program
- Bounty table

Until captured: gentle, manual-paced traffic only; no scanners.

## What they pay for / what they ignore
- Availability/confidentiality/integrity requirements are **low** on the wildcards and **high** on the Grammarly mobile apps. Severity on mobile may rate higher.
- (fill in from policy + experience)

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
