#!/usr/bin/env bash
# Dev only: print an access token of the local Keycloak for client web_app (authorization code flow with curl).
# web_app does not allow the password grant and admin-cli tokens carry neither aud "account" nor sub,
# so this script logs in through the regular login form. Usage: scripts/dev_token.sh [user] [password]
set -euo pipefail
USER_NAME="${1:-admin}"; USER_PASS="${2:-admin}"
if [[ -f .env ]]; then set -a; source .env; set +a; fi
ISSUER="${OIDC_ISSUER_URI:-http://localhost:9080/realms/jhipster}"
CLIENT_ID="${OIDC_CLIENT_ID:-web_app}"
REDIRECT="http://localhost:65535/dev-token"  # never opened; matches the realm pattern http://localhost:*
JAR="$(mktemp)"; trap 'rm -f "$JAR"' EXIT
FORM=$(curl -sf -c "$JAR" -b "$JAR" -G "$ISSUER/protocol/openid-connect/auth" \
  --data-urlencode "client_id=$CLIENT_ID" --data-urlencode "response_type=code" \
  --data-urlencode "scope=openid" --data-urlencode "redirect_uri=$REDIRECT")
ACTION=$(echo "$FORM" | grep -o 'action="[^"]*"' | head -1 | sed 's/action="//;s/"$//;s/&amp;/\&/g')
LOCATION=$(curl -s -c "$JAR" -b "$JAR" -o /dev/null -w '%{redirect_url}' \
  --data-urlencode "username=$USER_NAME" --data-urlencode "password=$USER_PASS" "$ACTION")
CODE=$(python3 -c "import sys,urllib.parse as u;print(u.parse_qs(u.urlparse(sys.argv[1]).query)['code'][0])" "$LOCATION")
curl -sf -d grant_type=authorization_code -d "client_id=$CLIENT_ID" -d "code=$CODE" -d "redirect_uri=$REDIRECT" \
  "$ISSUER/protocol/openid-connect/token" | python3 -c "import sys,json;print(json.load(sys.stdin)['access_token'])"
