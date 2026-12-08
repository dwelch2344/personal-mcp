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
