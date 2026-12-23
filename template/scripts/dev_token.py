"""Dev only: print an access token of the local Keycloak for client web_app.

web_app does not allow the password grant and admin-cli tokens carry neither aud "account" nor sub, so this
logs in through the regular login form (authorization code flow). Usage: uv run poe -q token [user] [password]
"""

import html
import json
import os
import re
import sys
import urllib.error
import urllib.request
from pathlib import Path
from urllib.parse import parse_qs, urlencode, urlparse

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from config.env import load_dotenv  # noqa: E402

REDIRECT = "http://localhost:65535/dev-token"  # never opened; matches the realm pattern http://localhost:*


class _NoRedirect(urllib.request.HTTPRedirectHandler):
    """The login answers with a redirect that carries the code: it is read, not followed."""

    def redirect_request(self, *args: object, **kwargs: object) -> None:
        return None


def main(user: str = "admin", password: str = "admin") -> int:  # noqa: S107 (seeded user of the local realm)
    load_dotenv(ROOT / ".env")
    issuer = os.environ.get("OIDC_ISSUER_URI", "http://localhost:9080/realms/jhipster")
    client_id = os.environ.get("OIDC_CLIENT_ID", "web_app")
    opener = urllib.request.build_opener(_NoRedirect())

    query = urlencode({"client_id": client_id, "response_type": "code", "scope": "openid", "redirect_uri": REDIRECT})
    try:
        with opener.open(f"{issuer}/protocol/openid-connect/auth?{query}") as response:
            form = response.read().decode()
            # Keycloak marks its cookies Secure. Browsers accept that on http://localhost; Python's cookie
            # jar does not, so the cookies of the login form are sent back by hand.
            cookies = "; ".join(cookie.split(";", 1)[0] for cookie in response.headers.get_all("Set-Cookie", []))
    except urllib.error.URLError:
        sys.exit(f"No answer from {issuer}: is Keycloak up (uv run poe up)?")
    action = re.search(r'action="([^"]+)"', form)
    if action is None:
        sys.exit(f"No login form at {issuer}")
    credentials = urlencode({"username": user, "password": password}).encode()
    login = urllib.request.Request(html.unescape(action.group(1)), data=credentials, headers={"Cookie": cookies})  # noqa: S310
    location = ""
    try:
        opener.open(login).close()  # 200: the form again, with an error
    except urllib.error.HTTPError as response:
        location = response.headers.get("Location", "")
    code = parse_qs(urlparse(location).query).get("code")
    if not code:
        sys.exit("Login failed: check the user and the password")

    body = {"grant_type": "authorization_code", "client_id": client_id, "code": code[0], "redirect_uri": REDIRECT}
    with opener.open(f"{issuer}/protocol/openid-connect/token", data=urlencode(body).encode()) as response:
        print(json.load(response)["access_token"])
    return 0


if __name__ == "__main__":
    sys.exit(main(*sys.argv[1:3]))
