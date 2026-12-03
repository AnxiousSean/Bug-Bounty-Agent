# Matomo lab (local only)

Policy: "If you want to test out Matomo you can easily set up your own instance." Every
automated tool (sqlmap, ffuf, Burp active scan) runs **here only**, never against matomo.cloud.

## Bring it up
```bash
cd lab && docker compose up -d
```
Open http://127.0.0.1:8080 and finish the installer (the DB settings are filled in from the
environment). Create superuser `su`, first website "Site 0" (becomes idSite 1).

Then: Administration > Personal > Security > **Create new token** for `su`, and:
```bash
SU_TOKEN=<that token> SU_LOGIN=su SU_PASSWORD='<su password>' ./seed.sh
```
Save the per-user tokens and the three `su@view|write|admin` scoped tokens it prints. Disable browser-triggered archiving only if a test
needs pre-processed segments (System > General settings).

## The test grid
| user   | Site A (id 2)            | Site B (id 3) |
|--------|--------------------------|---------------|
| viewA  | view                     | —             |
| writeA | write + tagmanager_write | —             |
| adminA | admin                    | —             |
| viewB  | —                        | view          |
| adminB | —                        | admin         |

Site Z (id 4) is **sacrificial**: viewA/writeA/adminA have the same roles there as on A, and user
`sacrificial` exists only to be the target of user-management calls. Automated tests touch only Z.

An authz finding = a request with a lower/other user's token that reads or changes something
outside that user's row. Anything that stays inside the row is excluded by policy.

## Token access-level test (6.0.0 feature)
Differential: same call with a real `view` user vs. the superuser's token limited to `view`.
Baseline DENIED + scoped not DENIED = candidate scope leak.
```bash
python3 ../tools/token_scope_test.py --baseline-token <viewA> --scoped-token <su@view> --site 4 --out results-view.csv
```
```bash
python3 ../tools/token_scope_test.py --baseline-token <writeA> --scoped-token <su@write> --site 4 --out results-write.csv
```
```bash
python3 ../tools/token_scope_test.py --baseline-token <adminA> --scoped-token <su@admin> --site 4 --out results-admin.csv
```
~470 methods x 2 calls each; a few minutes per run. Send me the CSVs (or just the LEAK? lines).

## Watching SQL
```bash
docker compose exec db tail -f /var/lib/mysql/general.log
```

## Burp
Target scope: `^127\.0\.0\.1$` port 8080 only. Autorize: paste viewB's session cookie / token.

## Reset
```bash
docker compose down -v
```
