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
SU_TOKEN=<that token> ./seed.sh
```
Save the five per-user tokens it prints. Disable browser-triggered archiving only if a test
needs pre-processed segments (System > General settings).

## The test grid
| user   | Site A (id 2)            | Site B (id 3) |
|--------|--------------------------|---------------|
| viewA  | view                     | —             |
| writeA | write + tagmanager_write | —             |
| adminA | admin                    | —             |
| viewB  | —                        | view          |
| adminB | —                        | admin         |

An authz finding = a request with a lower/other user's token that reads or changes something
outside that user's row. Anything that stays inside the row is excluded by policy.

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
