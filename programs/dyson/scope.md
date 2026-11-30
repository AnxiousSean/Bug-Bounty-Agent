# Dyson — HackerOne Program Scope

> Authoritative in-scope / out-of-scope reference for this engagement.
> Source: user-provided HackerOne scope CSV + Burp scope JSON (exported 2026-11-30).
> **Check every target against this file before touching it.** When unsure → ask.

## Program notes
- Program: Dyson (HackerOne).
- Max severity for the in-scope web/app/hardware assets: **critical**.
- CIA requirement on core assets: availability=high, confidentiality=high, integrity=high.
- "Other Dyson Assets": reports welcomed for anything **owned/managed by Dyson**; if unsure whether something is a Dyson asset, **contact the program first**.
- "Github findings": leaked credentials / secrets on GitHub that pose a risk to Dyson — evaluated case-by-case.

## Environment constraint (important)
- Dyson's estate is behind **Cloudflare bot management**. Requests from this sandbox's
  datacenter egress IP get a hard `403 "you have been blocked"` on the first hit.
- Live request-sending from this container is unreliable (incl. replaying captures).
- Working model: recon / endpoint-mining / static analysis / PoC-crafting happen here;
  **live requests are sent from a clean residential IP (user's Burp + authenticated session).**
- Do NOT attempt to spoof browser fingerprints to defeat the WAF — detection evasion, out of bounds.

---

## IN SCOPE — eligible for bounty & submission

### Mobile apps
- iOS — Dyson Link App, Apple Store ID `993135524`
- Android — Dyson Link App, package `com.dyson.mobile.android`

### Hardware
- Dyson Connected Products (IoT Hardware)

### Wildcard / API namespaces (HIGH VALUE)
- `*.cp.dyson.com` — connected-products namespace: APIs for **registration and control of
  Dyson connected products**. Primary target for ATO / mass-PII / IDOR / device control.

### Regional APIs (`api.*`) — HIGH VALUE (account/order/PII data)
api.dyson.com, api.fi.dyson.com, api.dyson.co.uk, api.dyson.se, api.dyson.dk,
api.dyson.it, api.dyson.es, api.dyson.at, api.dyson.nl, api.dyson.be, api.dyson.pt,
api.dyson.no, api.dyson.de, api.dyson.ch, api.dyson.fr, api.dyson.ie, api.dysoncanada.ca

### Web storefronts (`www.*` unless noted)
www.dyson.com, www.dyson.co.uk, www.dysoncanada.ca, www.dyson.it, www.dyson.ie,
www.dyson.ch, www.dyson.se, www.dyson.nl, www.dyson.at, www.dyson.be, www.dyson.pt,
www.dyson.de, www.dyson.fr, www.dyson.no, www.dyson.dk, www.dyson.es, www.fi.dyson.com,
www.dyson.pl, www.dyson.in, www.dyson.com.mx, www.dyson.com.sg, www.dyson.co.kr,
www.dyson.co.nz, www.dyson.com.tr, www.dyson.ae, www.dyson.co.il, www.dyson.com.au,
www.dyson.hk, www.dyson.co.th, www.dyson.my, shop.dyson.co.za, www.sa.dyson.com,
www.dyson.cz, www.dyson.hu, www.dyson.co.jp, www.dyson.com.ro, www.dyson.vn,
www.dyson.cn, www.dyson.com.ua, shop.dyson.tw, www.dyson.tw, www.gr.dyson.com,
www.dyson.com.ee

### Catch-all
- "Other Dyson Assets" — any asset owned/managed by Dyson (confirm first if unsure).
- "Github findings" — leaked creds/secrets risking Dyson (case-by-case).

---

## OUT OF SCOPE — do NOT touch (eligible=false)
comm.dyson* / comms.* (pending review), bounce.dyson*, sakti3.com, on.dyson.co.uk,
sm2.dyson.com, sm3.dyson.com, m.shop.dyson.cn, register-dyson.co.kr,
mail.register-dyson.co.kr, jobs.dyson.com, reviews.dyson*, view.dyson.com,
test.oepay.dyson.cn, shop.dyson.co.kr, *central.dyson.com, centraltest.dyson.com,
central-test.dyson.com, shop.dyson.ru, jamesdysonfoundation.*, aio.shop.china-dyson.com,
q.dyson.cn, api.q.dyson.cn, fsc.dyson.com, auth.dysonrecall.com, 30secondbleeps.com,
www.dyson.ovh, dysontherapie.fr, svn.dyson.com, community.dyson.com, careers.dyson.com,
*dyson-demo.com, *.dynsystem.kr

> NOTE: `shop.dyson.ru` carries CIA ratings but eligible=false → **out of scope**.
> NOTE: anything matching `*central.dyson.com` is OOS even though `*.cp.dyson.com` is in scope — do not confuse them.

---

## Safety reminders (standing)
- Non-destructive only. No delete/modify/overwrite of data. No password/email/2FA changes.
  No placing/cancelling orders. Any state-changing action needs explicit user confirmation.
- Cross-user tests use ONLY user-owned accounts. Never touch a real third party's account.
- Access the minimum to prove a bug. Redact all real PII in notes/reports (e.g. `vic***@example.com`).
- Log every request/response for reproducibility.
- No DoS / load testing / resource exhaustion.
