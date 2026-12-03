#!/usr/bin/env python3
"""
Differential test for Matomo 6.0 token access levels — LOCAL LAB ONLY.

Every HTTP-callable API method is called twice with identical parameters:
  baseline : a token of a user whose REAL role is the level under test   (e.g. viewA)
  scoped   : a token of a MORE privileged user, limited to that level      (e.g. su, accessLevel=view)

Both should have the same rights on the sacrificial site. A method where the
baseline is DENIED but the scoped token is not is a candidate token-scope leak
(privilege escalation). Candidates still need manual confirmation — this script
only ranks where to look.

Safety:
  * refuses any BASE that is not 127.0.0.1 / localhost
  * every id-like parameter points at the sacrificial site / user / non-existent object ids
  * password-confirmation parameters get a WRONG password, so confirmed actions cannot complete
  * methods that send email/SMS, contact external services, or run heavy jobs are skipped
  * delete*/remove* methods run last, so an accidental success cannot break earlier tests
  * one request at a time with a small delay

Usage:
  python3 tools/token_scope_test.py \
      --baseline-token <viewA token> --scoped-token <su token scoped to view> \
      --site 4 --user sacrificial --out results-view.csv
"""
import argparse
import csv
import json
import re
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

SKIP = {
    # email / SMS
    "ScheduledReports.sendReport", "UsersManager.inviteUser", "UsersManager.resendInvite",
    "MobileMessaging.addPhoneNumber", "MobileMessaging.resendVerificationCode",
    # external services
    "Feedback.sendFeedbackForFeature", "Feedback.sendFeedbackForSurvey",
    "Marketplace.createAccount", "Marketplace.requestTrial", "Marketplace.startFreeTrial",
    "Marketplace.saveLicenseKey", "Marketplace.deleteLicenseKey",
    "MobileMessaging.setSMSAPICredential", "MobileMessaging.getCreditLeft",
    "AIProviders.testConnection", "SitesManager.detectConsentManager",
    # heavy jobs (can also trigger scheduled report emails)
    "CoreAdminHome.archiveReports", "CoreAdminHome.runScheduledTasks",
}
SKIP_PLUGINS = {"ExampleAPI", "ExamplePlugin", "ExampleUI", "ExampleReport", "TestRunner", "VisitorGenerator"}

DENIED_RE = re.compile(
    r"You can't access this resource|requires? (a |at least )?\S* ?(access|capability)|"
    r"must be logged in|not logged in|You are not allowed|NoAccess|"
    r"token_auth.*(invalid|not valid|limited)|Super ?User access", re.I)

NONEXISTENT_ID = "999999"


def param_value(name: str, site: str, user: str):
    n = name.lower()
    if n in ("idsite", "idsites", "siteid", "idsitestoexclude") or n.startswith("idsite"):
        return site
    if n in ("period",):
        return "day"
    if n in ("date", "startdate", "enddate"):
        return "yesterday"
    if n in ("userlogin", "login", "userlogins", "useroremail"):
        return user
    if "password" in n:
        return "Wrong-Passw0rd!lab"          # deliberately wrong: blocks confirmed actions
    if "email" in n:
        return "nobody@lab.test"
    if n == "idcontainer":
        return "zzz99999"
    if n.startswith("id"):
        return NONEXISTENT_ID
    if n == "access":
        return "view"
    if n in ("capabilities", "capability"):
        return "tagmanager_write"
    if "url" in n:
        return "https://z.lab.test"
    if n in ("segment", "definition"):
        return "visitCount>=1"
    if n in ("format",):
        return "json"
    return "labtest"


def call(base, token, plugin, method, params, timeout):
    data = {"module": "API", "method": f"{plugin}.{method}", "format": "json", "token_auth": token}
    data.update(params)
    body = urllib.parse.urlencode(data).encode()
    req = urllib.request.Request(f"{base}/index.php", data=body, method="POST")
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r:
            status, text = r.status, r.read().decode("utf-8", "replace")
    except urllib.error.HTTPError as e:
        status, text = e.code, e.read().decode("utf-8", "replace")
    except Exception as e:  # timeouts, connection errors
        return "NETERR", str(e)[:200]
    try:
        j = json.loads(text)
    except ValueError:
        j = None
    msg = j.get("message", "") if isinstance(j, dict) else ""
    if status == 401 or DENIED_RE.search(msg or ""):
        return "DENIED", (msg or text)[:200]
    if isinstance(j, dict) and j.get("result") == "error":
        return "ERROR", msg[:200]
    return "OK", text[:200].replace("\n", " ")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--base", default="http://127.0.0.1:8080")
    ap.add_argument("--catalog", default=str(Path(__file__).with_name("api_catalog_6.0.0.json")))
    ap.add_argument("--baseline-token", required=True)
    ap.add_argument("--scoped-token", required=True)
    ap.add_argument("--site", required=True, help="sacrificial idSite")
    ap.add_argument("--user", default="sacrificial", help="sacrificial userLogin")
    ap.add_argument("--only", help="regex on Plugin.method to limit the run")
    ap.add_argument("--delay", type=float, default=0.15)
    ap.add_argument("--timeout", type=float, default=60)
    ap.add_argument("--out", default="token_scope_results.csv")
    a = ap.parse_args()

    host = urllib.parse.urlparse(a.base).hostname
    if host not in ("127.0.0.1", "localhost"):
        sys.exit(f"Refusing: --base must be localhost (got {host}). This script is for the local lab only.")

    catalog = json.load(open(a.catalog))
    methods = [m for m in catalog
               if m["plugin"] not in SKIP_PLUGINS and f'{m["plugin"]}.{m["method"]}' not in SKIP
               and (not a.only or re.search(a.only, f'{m["plugin"]}.{m["method"]}'))]
    destructive = re.compile(r"^(delete|remove|uninstall|purge|anonymi[sz]e)", re.I)
    methods.sort(key=lambda m: bool(destructive.match(m["method"])))

    rows, leaks = [], []
    for i, m in enumerate(methods, 1):
        name = f'{m["plugin"]}.{m["method"]}'
        params = {}
        for p in m["params"]:
            lname = p["name"].lower()
            if p["required"] or lname.startswith("idsite"):
                params[p["name"]] = param_value(p["name"], a.site, a.user)
        b = call(a.base, a.baseline_token, m["plugin"], m["method"], params, a.timeout)
        time.sleep(a.delay)
        s = call(a.base, a.scoped_token, m["plugin"], m["method"], params, a.timeout)
        time.sleep(a.delay)
        flag = "LEAK?" if b[0] == "DENIED" and s[0] != "DENIED" else ""
        rows.append([name, b[0], s[0], flag, json.dumps(params), b[1], s[1]])
        if flag:
            leaks.append((name, s))
        print(f"[{i:3}/{len(methods)}] {name:60} baseline={b[0]:7} scoped={s[0]:7} {flag}", flush=True)

    with open(a.out, "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["method", "baseline", "scoped", "flag", "params", "baseline_msg", "scoped_msg"])
        w.writerows(rows)

    print(f"\nWrote {a.out}. {len(leaks)} candidate(s):")
    for name, (kind, msg) in leaks:
        print(f"  {name}: scoped={kind}: {msg}")
    print("Candidates are leads, not findings: confirm each by hand before writing anything up.")


if __name__ == "__main__":
    main()
