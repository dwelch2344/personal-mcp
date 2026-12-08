# Add a Bluesky account

Prerequisite: [local runtime](local-runtime.md). This works for a first or
additional account. The example alias is `bluesky_personal`; substitute a unique
alias everywhere when adding another account. Aliases must match
`[a-z][a-z0-9_]{0,23}` and cannot contain `__`.

## 1. Prepare private files

Confirm the alias does not already exist in accounts.toml. If it does, verify
that account instead of appending another block. Do not overwrite credentials.
For an env file that does not yet exist:

```sh
git check-ignore .env.bluesky_personal
umask 077
cp -n .env.bluesky.example .env.bluesky_personal
chmod 600 .env.bluesky_personal
```

Use this disabled block in accounts.toml, editing the existing default block
rather than duplicating it:

```toml
[accounts.bluesky_personal]
provider = "bluesky"
enabled = false
env_file = ".env.bluesky_personal"
tools = ["bluesky_author_feed", "bluesky_notifications", "bluesky_timeline"]
```

## 2. Browser handoff

The agent may open the public [Bluesky website](https://bsky.app) or
[official app-password guidance](https://bsky.social/about/blog/5-19-2023-user-faq).
Hand over browser control before sign-in or account security pages.

Ask the user to perform these steps:

1. Sign in to the intended account. Confirm its exact handle locally.
2. Open **Settings → Privacy and security → App passwords**. Some clients label
   this section **Advanced → App passwords**. The direct destination is
   [App passwords](https://bsky.app/settings/app-passwords); open it manually
   after takeover.
3. Create a dedicated app password named `personal-mcp-<alias>`. Leave access to
   direct messages unchecked. Use the app password, not the main account password.
4. Open the prepared file locally, for example by running this non-secret command:

   ```sh
   open -e .env.bluesky_personal
   ```

5. Fill these values directly in the editor, without shell quotes:

   ```dotenv
   BLUESKY_HANDLE=YOUR_FULL_HANDLE_WITHOUT_AT_SIGN
   BLUESKY_APP_PASSWORD=PASTE_APP_PASSWORD_HERE
   BLUESKY_PDS=https://bsky.social
   BLUESKY_ENABLE_DMS=false
   ```

   The PDS default is for Bluesky-hosted accounts. For a self-hosted account use
   its actual HTTPS PDS origin. Stop and identify the correct host if uncertain.
   The capitalized values above are instructions, not working credentials.
6. Save, close the editor and password page, return to a public page, and tell
   the agent **"Bluesky is ready"**. Never send the password in chat.

App passwords may allow writes at the provider even though this gateway exposes
only read tools. Keep the credential revocable and dedicated to this gateway.

## 3. Enable and verify

After the user's confirmation, enable this alias and follow
[startup and discovery](verification.md#start-or-reconfigure).
Then run this check inside its container. It prints no handles, tokens, or posts:

```sh
docker compose -f compose.generated.json exec -T account_bluesky_personal python - <<'PY'
import os
import sys
import server

stage = "authentication"
try:
    token = server.bsky_session()
    identity = server.call(server.BSKY + "com.atproto.server.getSession", token)
    if identity.get("handle", "").casefold() != os.environ["BLUESKY_HANDLE"].casefold():
        raise ValueError("Account mismatch")
    print("Bluesky authenticated identity matches configured handle: PASS")
    stage = "timeline"
    timeline = server.bluesky_timeline(1)
    if not isinstance(timeline.get("feed"), list):
        raise ValueError("Unexpected timeline response")
    print("Bluesky timeline read: PASS; items:", len(timeline["feed"]))
    stage = "notifications"
    notifications = server.bluesky_notifications(1)
    if not isinstance(notifications.get("notifications"), list):
        raise ValueError("Unexpected notifications response")
    print("Bluesky notifications read: PASS; items:", len(notifications["notifications"]))
except Exception:
    print("Bluesky check FAILED at", stage, "(details suppressed)")
    sys.exit(1)
PY
```

An empty feed or notification list is valid. If authentication fails, have the
user check the handle, app password, PDS origin, and raw env-file formatting
locally. Do not print the response or retry repeatedly. If file values change,
recreate the account container before retrying; a restart alone keeps old env.

Finish with a tool call through the gateway as described in the verification
runbook. Record each stage separately. DMs remain disabled unless the user later
requests them and explicitly grants the additional permission and tool allowlist.

## Remove or rotate

Follow [removal](verification.md#disable-or-remove-an-account). Revoke the
dedicated app password from App passwords while the user controls the sensitive
page. For rotation, the user replaces the local password, then the agent
recreates and rechecks the account container.
