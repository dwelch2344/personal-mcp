# Local deployment handoff

Point Codex at this repository on the always-on host and ask:

> Read AGENTS.md, README.md and DEPLOY.md. Check prerequisites. Build and run v1. Walk me through adding my Bluesky and Mastodon accounts using local ignored env files, never chat or commits. Verify each enabled account independently and test tool discovery. Set up my OpenAI Secure MCP Tunnel using the official client and a restricted key. Verify the connected tools from ChatGPT if my account supports it. Configure an appropriate launchd user agent on macOS or systemd user service on Linux, after confirming the exact executable, profile and secret storage. Ensure it restarts after failures and reboots. Do not generate credentials, expose ports, or change firewall rules. Track code changes using issues, branches and PRs.

## Checklist
- Install Docker and Python. Confirm Docker Compose >= 2.30 and that Docker daemon starts after login/reboot as appropriate.
- Launch setup.sh, select accounts, protect files with chmod 600, enable only necessary tools.
- Run the official tunnel client doctor and verify tool discovery (no account credentials in logs).
- Confirm account-specific notifications and messages with the intended account only.
- Keep the machine awake when plugged in; service configuration is host-specific.
- Store tunnel key in a local restricted secret file or OS keychain. Do not place it in account env files.
- Confirm client and worker recover after restart. Revoke removed account credentials.

## Local Python and first accounts

Use Python 3.11 or newer on the host; the macOS system Python may be too old.
With a supported interpreter, prepare an ignored virtual environment and activate
it before running the setup scripts or a local MCP client:

```sh
python3.12 -m venv .venv
. .venv/bin/activate
python -m pip install -r requirements.txt
python -m unittest discover -s tests -v
./scripts/setup.sh
```

If Python is installed per user or inside the project, use that interpreter's
absolute path in the first command. A service manager or tunnel launcher must
also put the supported interpreter on PATH; it does not inherit an interactive
shell's virtual environment automatically. A private launcher under `.local/`
can set PATH to the absolute `.venv/bin` directory and then exec the absolute
`scripts/mcp-stdio.sh` path. Build the gateway with setup.sh before connecting.
The stdio launcher suppresses gateway build progress to keep its stdout reserved
for MCP messages, including when a missing image must be built.

Fill `.env.bluesky_personal` and `.env.mastodon_personal` locally and keep their
permissions at 600. Never paste credentials into chat or command arguments.
For Bluesky, use a revocable [app password](https://bsky.app/settings/app-passwords)
and leave DMs disabled for the initial check. For Mastodon, create an application
under your server's Preferences > Development and grant only `read:accounts`,
`read:notifications`, and `read:statuses`. These cover identity verification,
notifications, and the home timeline; see the official
[scope documentation](https://docs.joinmastodon.org/api/oauth-scopes/).
Start with these tools only:

- Bluesky: `bluesky_author_feed`, `bluesky_notifications`, `bluesky_timeline`.
- Mastodon: `mastodon_notifications`, `mastodon_home`.

Enable each configured alias in accounts.toml, regenerate configuration, and
verify discovery plus an authenticated read for each account independently.
Report only success/failure or item counts during setup, never tokens or returned
posts and notifications. Container discovery alone does not verify credentials.
