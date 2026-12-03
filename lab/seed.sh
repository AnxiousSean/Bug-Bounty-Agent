#!/usr/bin/env bash
# Seeds the LOCAL lab with the authorization test grid. Refuses to run against anything but localhost.
#   Usage: SU_TOKEN=<superuser token_auth> ./seed.sh
set -euo pipefail
BASE="${BASE:-http://127.0.0.1:8080}"
case "$BASE" in http://127.0.0.1:*|http://localhost:*) ;; *) echo "Refusing: BASE must be localhost" >&2; exit 1;; esac
: "${SU_TOKEN:?set SU_TOKEN to the superuser token_auth (Personal > Security > Auth tokens)}"
: "${SU_LOGIN:?set SU_LOGIN to the superuser login}"
: "${SU_PASSWORD:?set SU_PASSWORD to the superuser password (used only to mint scoped tokens)}"
PW='LabPassw0rd!lab'   # password for all test users — lab only

api() { # api Method key=value ...   (POST, superuser token)
  local m="$1"; shift
  local args=(--data-urlencode "module=API" --data-urlencode "method=$m" --data-urlencode "format=json" --data-urlencode "token_auth=$SU_TOKEN")
  for kv in "$@"; do args+=(--data-urlencode "$kv"); done
  curl -sS -X POST "$BASE/index.php" "${args[@]}"; echo
}

echo "== sites"; api SitesManager.addSite "siteName=Site A (victim)"   "urls[]=https://a.lab.test"
               api SitesManager.addSite "siteName=Site B (attacker)" "urls[]=https://b.lab.test"
# Site 1 is created by the installer; we use 2 (=A) and 3 (=B). Check the ids printed above.
               api SitesManager.addSite "siteName=Site Z (sacrificial)" "urls[]=https://z.lab.test"
A=2; B=3; Z=4

echo "== users"
for u in viewA writeA adminA viewB adminB sacrificial; do api UsersManager.addUser "userLogin=$u" "password=$PW" "email=$u@lab.test"; done
api UsersManager.setUserAccess userLogin=viewA  access=view  idSites=$A
api UsersManager.setUserAccess userLogin=writeA access=write idSites=$A
api UsersManager.setUserAccess userLogin=adminA access=admin idSites=$A
api UsersManager.setUserAccess userLogin=viewB  access=view  idSites=$B
api UsersManager.setUserAccess userLogin=adminB access=admin idSites=$B
api UsersManager.addCapabilities userLogin=writeA "capabilities[]=tagmanager_write" idSites=$A
# same roles on the sacrificial site Z — the token-scope test only ever targets Z
api UsersManager.setUserAccess userLogin=viewA  access=view  idSites=$Z
api UsersManager.setUserAccess userLogin=writeA access=write idSites=$Z
api UsersManager.setUserAccess userLogin=adminA access=admin idSites=$Z
api UsersManager.addCapabilities userLogin=writeA "capabilities[]=tagmanager_write" idSites=$Z

echo "== per-user tokens (save these)"
for u in viewA writeA adminA viewB adminB; do
  printf '%s: ' "$u"
  curl -sS -X POST "$BASE/index.php" --data-urlencode module=API --data-urlencode method=UsersManager.createAppSpecificTokenAuth \
    --data-urlencode format=json --data-urlencode "userLogin=$u" --data-urlencode "passwordConfirmation=$PW" --data-urlencode "description=lab-$u"; echo
done

echo "== superuser tokens LIMITED to each level (for tools/token_scope_test.py)"
for lvl in view write admin; do
  printf 'su@%s: ' "$lvl"
  curl -sS -X POST "$BASE/index.php" --data-urlencode module=API --data-urlencode method=UsersManager.createAppSpecificTokenAuth \
    --data-urlencode format=json --data-urlencode "userLogin=$SU_LOGIN" --data-urlencode "passwordConfirmation=$SU_PASSWORD" \
    --data-urlencode "description=lab-su-scoped-$lvl" --data-urlencode "accessLevel=$lvl"; echo
done
echo "Site ids used: A=$A B=$B Z(sacrificial)=$Z — verify against the addSite output above."
