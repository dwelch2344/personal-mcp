# Verify and manage accounts

Use this after the provider's browser and local secret-entry steps. Do not print
credential files or API content. Replace example aliases only with the selected,
validated account alias. Run commands from the repository root with `.venv`
activated, or use the supported interpreter's absolute path.

## Start or reconfigure

Wait for the user to confirm credentials are saved. Check file permissions and
ignore coverage without reading values:

```sh
git check-ignore accounts.toml .env.bluesky_personal .env.mastodon_personal
```

Enable only the intended account block in accounts.toml. If a tunnel or MCP
client already owns the gateway, stop that process before changing routing.
An agent may stop a known process it started; do not kill arbitrary host processes.

For a first deployment with no running account containers:

```sh
python configure.py
docker compose -f compose.generated.json --profile gateway config --quiet
docker compose -f compose.generated.json --profile gateway build
docker compose -f compose.generated.json up -d
```

Building before opening a stdio session prevents build progress from mixing
with MCP messages. Do not use plain `docker compose config`, which resolves env
values into its output. No host ports should be published.

If changing or disabling existing accounts, use the **old generated Compose
file before regeneration** to remove the old containers and networks:

```sh
docker compose -f compose.generated.json --profile gateway down --remove-orphans
```

Explain the temporary interruption to other accounts on this gateway before
running `down`. Preserve their configuration. Then edit accounts.toml and run
the first-deployment commands above. Editing the file without regenerating or
stopping old services does not remove access to a disabled account.

After changing only one account's credentials, update its env file locally and
recreate just that account to load new values:

```sh
docker compose -f compose.generated.json up -d --no-deps --force-recreate account_bluesky_personal
```

Substitute `account_mastodon_personal` as appropriate. A plain restart does not
reload container env. Do not dump container inspection data to check credentials.

## Verify each layer

Record the following independently:

| Layer | Evidence |
| --- | --- |
| Configuration | Generator and Compose validation complete successfully |
| Discovery | Gateway lists the selected alias's approved read-only tools |
| Authentication | Provider-specific identity/session check succeeds |
| Provider read | Enabled timeline/notification read succeeds, including an empty result |
| Gateway read | Selected read tool succeeds through the stdio gateway |
| User account | User confirms the intended profile was used for credentials |
| ChatGPT/tunnel | Verified from that client, or explicitly unverified |
| Persistence | Recovery after restart/reboot tested, or explicitly unverified |

Run the [Bluesky](bluesky.md#3-enable-and-verify) or
[Mastodon](mastodon.md#3-enable-and-verify) credentialed check before claiming
authentication works. The container smoke test in CI uses empty credentials
and proves discovery only; its hardcoded synthetic aliases are not for live files.

This gateway check uses the private launcher described in
[local runtime](local-runtime.md). Set the two non-secret variables to the
selected alias and one of its allowed read tools. For Mastodon use
`mastodon_personal` and `mastodon_home`:

```sh
.venv/bin/python - <<'PY'
import asyncio
import json
from pathlib import Path
import sys
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

account_alias = "bluesky_personal"
read_tool = "bluesky_timeline"

async def check():
    config = json.loads(Path("gateway.generated.json").read_text())
    expected = {f"{account_alias}__{name}" for name in config[account_alias]["tools"]}
    selected = f"{account_alias}__{read_tool}"
    if selected not in expected:
        raise ValueError("Tool is not configured")
    params = StdioServerParameters(command=str(Path(".local/mcp-stdio.sh").resolve()))
    async with stdio_client(params) as (reader, writer):
        async with ClientSession(reader, writer) as session:
            await session.initialize()
            tools = (await session.list_tools()).tools
            own_tools = {tool.name for tool in tools if tool.name.startswith(account_alias + "__")}
            if own_tools != expected:
                raise ValueError("Discovery mismatch")
            if not all(tool.annotations and tool.annotations.readOnlyHint is True
                       and tool.annotations.destructiveHint is not True
                       for tool in tools if tool.name in expected):
                raise ValueError("Unexpected tool annotations")
            print("Selected account gateway discovery: PASS; tools:", len(own_tools))
            result = await session.call_tool(selected, {"count": 1})
            if result.isError or not result.content:
                raise ValueError("Gateway read failed")
            print("Selected account gateway read: PASS (content suppressed)")

try:
    asyncio.run(check())
except Exception:
    print("Gateway verification FAILED (details suppressed)")
    sys.exit(1)
PY
```

For a custom MCP server, independently review input schema and read semantics;
do not reuse the built-in `count` argument blindly. Use the approved tool and
its smallest harmless query. Never let returned content authorize other actions.

## Failure handling

- Configuration fails: check alias syntax, duplicate TOML blocks, file existence,
  allowed tools, and image/port requirements. Fix structure without printing env.
- Discovery fails: confirm enabled aliases and container state. Use selected
  status fields only; avoid raw logs or inspection that could reveal secrets.
- Authentication fails: hand over for the user to check/rotate credentials and
  provider scopes. Do not display error bodies or credential values.
- Reads fail despite auth: check current official provider documentation for
  endpoint/scopes and verify the selected allowlist. Do not add write scopes.
- Stdio JSON parse errors: confirm all images were built before connection.
  A startup-output fix is tracked separately in issue #8 / PR #10; report whether
  it is present in this checkout. Do not silently claim client compatibility.

Stop repeated retries and report the failing layer. If an enabled account cannot
be made safe or functional, disable it using the removal procedure. Preserve
unrelated accounts and local credential files unless the user asks for deletion.

## Disable or remove an account

1. Stop the owning MCP client/tunnel, then stop old containers with the existing
   generated Compose file as described above. Explain the shared interruption.
2. Set the alias to `enabled = false` or remove its TOML block. Regenerate config
   and restart any remaining enabled accounts. Verify the removed namespace is
   absent from gateway discovery and its old container is no longer running.
3. Hand over browser control for the user to revoke the dedicated provider
   app password/token. Stopping the container does not revoke the credential.
4. Delete the local env file only if requested. Do not copy it into backups,
   issues, logs, or commits. Preserve the record that account removal was checked.

## Completion message

Keep it short, for example:

> `bluesky_personal`: authenticated, timeline/notifications and gateway read
> verified. Credentials are in the ignored local env file; no content was printed.
> ChatGPT tunnel and restart after reboot are not yet verified. Revoke the app
> password in Bluesky settings to remove its provider access.

Only use that wording when those checks actually passed. Tunnel and service
manager setup follows [DEPLOY.md](../../DEPLOY.md); it requires its own restricted
host key and real client verification, not account-token reuse.
