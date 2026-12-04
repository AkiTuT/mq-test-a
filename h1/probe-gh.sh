#!/usr/bin/env bash
# H12: ¿Mergify acepta el GITHUB_TOKEN (ghs_) de un workflow como credencial, y con qué alcance?
# Investigación HackerOne sobre orgs propias. Imprime solo status y error_code.
set -u
API="https://api.mergify.com/v1"; UA="h1-research (HackerOne)"
O="h1lab-mrg-a"; R="mq-test-a"
T="${GHT:?}"; echo "::add-mask::$T"
echo "token prefix: ${T:0:4}"
call() {
  local m="$1" p="$2" code
  code=$(curl -sS -o /tmp/c.json -w '%{http_code}' -A "$UA" -X "$m" "$API$p" -H "Authorization: Bearer $T" -H 'content-type: application/json')
  echo "CALL $m $p -> $code $(jq -c '.error_code // (.detail|tostring|.[0:110]) // (keys|tostring)' /tmp/c.json 2>/dev/null)"
  rm -f /tmp/c.json; sleep 1
}
call GET    "/user"
call GET    "/application"
call GET    "/repos/$O/$R/merge-queue/status"
call GET    "/repos/$O/$R/merge-queue/pause"
call GET    "/orgs/$O/merge-queue/policies"
call GET    "/ci/$O/oidc/trust-policies"
call GET    "/orgs/$O/role-grants"
call DELETE "/repos/$O/$R/merge-queue/pause"
call GET    "/repos/h1lab-mrg-b/mq-test-b/merge-queue/status"
call GET    "/ci/h1lab-mrg-b/oidc/trust-policies"
echo FIN
