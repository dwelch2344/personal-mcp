# Provider onboarding runbooks

These are executable walkthroughs for an agent helping someone connect personal
accounts. Start here when the user says "let's add a new provider". Complete one
account at a time, show short progress updates, and keep a clear record of what
was actually verified. Account setup stays local; do not commit configuration.

## Choose a path

| User intent | Runbook |
| --- | --- |
| Prepare this machine | [Local runtime](local-runtime.md) |
| Add a Bluesky account, including another account | [Bluesky](bluesky.md) |
| Add a Mastodon account, including another account | [Mastodon](mastodon.md) |
| Add another service or bring an existing MCP server | [New providers](new-provider.md) |
| Start, verify, reconnect, disable, or remove an account | [Verification and lifecycle](verification.md) |

Ask only for missing non-secret information: provider, a descriptive alias, and
the server origin for Mastodon or a self-hosted Bluesky PDS. Suggest
`bluesky_personal` or `mastodon_personal` for the first account. If the user says
"new provider" without naming a service, ask which service they mean while
checking local prerequisites. Do not interpret that phrase as authorization to
install an arbitrary third-party server.

## Agent workflow

1. Read AGENTS.md and inspect Git status before changing files. Select or create
   a GitHub issue before changes. Branch from main as `issue-<number>/<slug>`.
   Preserve existing local accounts and other people's uncommitted work.
2. Check [the runtime](local-runtime.md). Read configuration structure as needed,
   but never dump credential files or environment variables into tool output.
3. Pick a unique account alias and explicit tool allowlist. Reuse the provider
   runbook for each additional account; give it its own env file and container.
4. Prepare an ignored env file with permissions 600 and a disabled TOML block.
5. Guide browser navigation up to the sensitive boundary below. Have the user
   create credentials and enter them locally. Wait for their confirmation.
6. Enable and verify the account using [the lifecycle runbook](verification.md).
   Successful discovery alone does not establish that authentication works.
7. Report evidence for this account, what remains unverified, and how to restart
   or revoke it. Open a PR for tracked changes, with tests and review notes.
   Local-only configuration needs no empty PR. Never merge without approval.

## Browser and secret-entry handoff

Agents may use the browser to open public help, identify the correct service,
and navigate non-sensitive pages. Use connected provider tools where appropriate;
they do not replace credentials for this independently hosted gateway.

**Hand over before login, account security, developer application details,
password creation, token display, or any page that may expose a secret.** Use the
browser tool's documented manual-takeover mechanism before asking the user to
act. If browser control is unavailable, give the link and click steps directly.
Do not ask for new screenshots of these pages. Do not read the clipboard, browser
storage, network requests, password manager, or the editor after secrets are entered.

Use this handoff message, substituting only non-secret paths and settings:

> The next page can show a password or token. Please take control, follow the
> steps below, and paste it directly into the local file I prepared. Do not paste
> it into this chat or a terminal command. Save the file, close the secret page
> and editor, return the browser to a public page, then tell me you're ready.

While takeover is pending, do not make browser calls. Resume only after control
has been returned and the user confirms the sensitive pages are closed. Follow
the active browser tool's completion rules. Credential verification should load
secrets directly inside the account container and print only safe result summaries.

## Files and output

- Keep credentials in `.env.<alias>` only. TOML contains routing and tool names.
  With Compose raw env files, use `KEY=value` without shell quotes, `export`, or
  spaces around `=`. Do not source an env file as shell code.
- Use `git check-ignore` before writing secrets. Both Git and Docker ignore
  rules must exclude private env files. Only existing example templates belong
  in source; examples must contain no real credentials or account data.
- Never run full `env`, `printenv`, `docker inspect`, or unfiltered
  `docker compose config` during setup: they can expose credentials. Use
  `docker compose ... config --quiet` to validate configuration.
- Do not echo API responses, session objects, HTTP headers, or private posts.
  Catch verification errors and print a generic stage failure. Do not upload logs.
- Build/discovery checks can run with synthetic accounts. Credentialed checks
  require the user's local secret-entry step. Never invent a passing result.

Provider UI instructions were checked against official documentation on
2026-12-08. Labels can vary by server and client; consult the linked official
documentation when a step differs, and hand over before inspecting a sensitive page.
