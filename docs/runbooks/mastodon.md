# Add a Mastodon account

Prerequisite: [local runtime](local-runtime.md). The example alias is
`mastodon_personal`; substitute a unique alias for each additional account.
Aliases must match `[a-z][a-z0-9_]{0,23}` and cannot contain `__`.
Ask for the user's server origin, such as `https://mastodon.social`, without
asking for a password or token. Do not assume every account uses that server.

## 1. Prepare private files

Check whether the alias already exists in accounts.toml. Edit the existing
disabled block for a first account; append a unique block for another account.
Do not replace another account or overwrite an existing credential file.

```sh
git check-ignore .env.mastodon_personal
umask 077
cp -n .env.mastodon.example .env.mastodon_personal
chmod 600 .env.mastodon_personal
```

```toml
[accounts.mastodon_personal]
provider = "mastodon"
enabled = false
env_file = ".env.mastodon_personal"
tools = ["mastodon_notifications", "mastodon_home"]
```

## 2. Browser handoff

The agent may open the server's public homepage and
[official scope documentation](https://docs.joinmastodon.org/api/oauth-scopes/).
Hand over before login, developer settings, or any application-details page:
existing application pages can already display tokens and client secrets.

Ask the user to perform these steps:

1. Sign in to the intended account on the correct server. Confirm that account
   locally before creating an application.
2. Open **Preferences → Development → New application**. On standard Mastodon
   servers the manual destination is `<SERVER_ORIGIN>/settings/applications/new`.
   Server versions and mobile clients may use different labels; use the web UI.
3. Name the application `personal-mcp-<alias>`. Keep the default local/out-of-band
   redirect URI if offered (`urn:ietf:wg:oauth:2.0:oob`); no public callback or
   website is needed for this local personal token workflow.
4. Clear the default scopes. Select **only** `read:accounts`,
   `read:notifications`, and `read:statuses`. Do not select the broad `read`
   parent when granular scopes are available. Leave `write`, `follow`, `push`,
   and admin permissions unchecked. If the server cannot grant these scopes,
   stop and discuss the compatibility issue instead of expanding permissions.
5. Save the application, open its details, and copy **Your access token** locally.
   This must be a user token for this account, not the client secret, client ID,
   or an application-only token. See
   [Mastodon's token documentation](https://docs.joinmastodon.org/api/oauth-tokens/).
6. Open the prepared local file, for example:

   ```sh
   open -e .env.mastodon_personal
   ```

   Fill it directly in the editor, without shell quotes:

   ```dotenv
   MASTODON_ORIGIN=https://YOUR_SERVER_HOST
   MASTODON_ACCESS_TOKEN=PASTE_YOUR_USER_ACCESS_TOKEN_HERE
   ```

   Use an HTTPS origin with no trailing API/profile path. The capitalized values
   are instructions, not working credentials. Do not paste a token into chat or
   a terminal command.
7. Save and close the editor and application details, return the browser to a
   public page, and tell the agent **"Mastodon is ready"**.

## 3. Enable and verify

After confirmation, follow [startup and discovery](verification.md#start-or-reconfigure).
Run this inside the account container. It confirms a user identity and performs
the two enabled reads without printing profile details, tokens, or content:

```sh
docker compose -f compose.generated.json exec -T account_mastodon_personal python - <<'PY'
import os
import sys
import urllib.parse
import server

stage = "configuration"
try:
    origin = os.environ["MASTODON_ORIGIN"].rstrip("/")
    parsed = urllib.parse.urlsplit(origin)
    if (parsed.scheme != "https" or not parsed.hostname or parsed.username
            or parsed.password or parsed.path or parsed.query or parsed.fragment):
        raise ValueError("Invalid origin")
    stage = "authentication"
    account = server.call(origin + "/api/v1/accounts/verify_credentials",
                          os.environ["MASTODON_ACCESS_TOKEN"])
    if not account.get("id") or not account.get("username"):
        raise ValueError("No authenticated user")
    print("Mastodon authenticated user token: PASS")
    stage = "home timeline"
    home = server.mastodon_home(1)
    if not isinstance(home, list):
        raise ValueError("Unexpected timeline response")
    print("Mastodon home timeline read: PASS; items:", len(home))
    stage = "notifications"
    notifications = server.mastodon_notifications(1)
    if not isinstance(notifications, list):
        raise ValueError("Unexpected notifications response")
    print("Mastodon notifications read: PASS; items:", len(notifications))
except Exception:
    print("Mastodon check FAILED at", stage, "(details suppressed)")
    sys.exit(1)
PY
```

The identity check establishes a user token, not which person the user intended.
Before claiming the account is correct, have the user confirm privately that
the application was created under their intended profile. Empty lists are valid.
For a failure, have the user inspect token type, server origin, scopes, and file
formatting locally. Do not print the API error body. After editing credentials,
recreate the container before retrying.

Complete a tool call through the gateway using the verification runbook. Direct
conversations are outside this initial allowlist; add them only at user request
after checking their required scopes and privacy expectations.

## Remove or rotate

Follow [removal](verification.md#disable-or-remove-an-account). With browser
control handed over, have the user revoke/delete the dedicated application on
their server. For rotation, replace the local token, recreate the container,
and repeat the checks. Never copy a token between independent accounts.
