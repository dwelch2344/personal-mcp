# Personal MCP

A private-by-default, self-hosted MCP gateway for your personal accounts. Run it on an always-on Mac or Linux machine and connect ChatGPT through OpenAI Secure MCP Tunnel. Add as many independent account instances as you need without changing code.

## Supported providers

| Provider | Read-only capabilities |
| --- | --- |
| Bluesky | Public author feeds, timeline, notifications, optional private conversations/messages |
| Mastodon | Home timeline, notifications, direct conversations |
| Custom MCP | Trusted digest-pinned Streamable HTTP container with an explicit read-only tool allowlist |

Each enabled alias gets its own container, credentials and Docker network. The gateway holds no provider credentials and exposes tools under names such as `bluesky_personal__bluesky_notifications`. No provider is enabled by default.

## Run v1

For guided setup, tell your agent **"Let's add a Bluesky account"**, **"Let's add
a Mastodon account"**, or **"Let's add a new provider"**. Start with the
[onboarding runbooks](docs/runbooks/README.md). They include local commands,
browser handoffs for sensitive steps, account verification, and removal.

Prerequisites: Python 3.11+, Docker Engine/Desktop and Docker Compose 2.30+ (raw env file support), and an always-on host.

```sh
git clone https://github.com/dwelch2344/personal-mcp.git
cd personal-mcp
./scripts/setup.sh
```

Edit `accounts.toml`, enable desired aliases, and fill their corresponding `.env.<alias>` files. To create another account, copy a provider template and duplicate a TOML block under a unique alias (for example `bluesky_work`).

```sh
cp .env.bluesky.example .env.bluesky_work
chmod 600 .env.bluesky_work
```

```toml
[accounts.bluesky_work]
provider = "bluesky"
enabled = true
env_file = ".env.bluesky_work"
tools = ["bluesky_author_feed", "bluesky_notifications", "bluesky_timeline"]
```

App passwords and Mastodon tokens must be revocable. Restrict Mastodon scopes to read only. Bluesky app passwords may still permit writes; the gateway exposes no write tools. Use the correct HTTPS PDS for the account; set `BLUESKY_ENABLE_DMS=true` only if you intend to expose private messages and the app password has DM permission. Disable any tool by removing it from the allowlist. Never put secrets in TOML or commit account env files.

## Connect OpenAI Secure MCP Tunnel

Install the official tunnel client from https://github.com/openai/tunnel-client/releases. Create a tunnel in the appropriate OpenAI Platform/workspace settings. Obtain a restricted control-plane API key. Keep the key on the host, separate from account files.

Set CONTROL_PLANE_API_KEY and TUNNEL_ID in your private shell (or a restricted local service-manager configuration). From the repo directory:

```sh
tunnel-client init --sample sample_mcp_stdio_local --profile personal-mcp \
  --tunnel-id "$TUNNEL_ID" --mcp-command "$(pwd)/scripts/mcp-stdio.sh"
tunnel-client doctor --profile personal-mcp --explain
tunnel-client run --profile personal-mcp
```

The tunnel client launches the stdio gateway container, whose wrapper starts the enabled upstreams. No inbound ports are published. In ChatGPT web, add a custom MCP server and select the tunnel. Availability depends on account/workspace permissions; Dottie compatibility must be tested.

Use a service manager to keep the host tunnel process running after login/reboot (see DEPLOY.md). Stop the tunnel before changing account configuration; stop old containers with `docker compose -f compose.generated.json --profile gateway down --remove-orphans`, edit configuration, then restart the tunnel. This ensures disabled accounts do not remain running.

## Add other providers

See `accounts.example.toml` for the custom MCP template. Use an independently reviewed container image pinned to a digest. It must run non-root, listen on its private container interface at the configured port, expose Streamable HTTP at /mcp, read its account credentials from its env file, and annotate approved tools as read-only. The gateway does not depend on a third-party registry or dynamically install packages. Tool annotations are not a security guarantee: review each tool and scope the provider token independently. Tool discovery currently uses the first page of upstream results. No arbitrary commands, admin tools, or write tools are exposed.

## Security

Containers run without root privileges, added capabilities, host mounts other than the gateway's non-secret read-only routing config, or Docker socket access. Each account has an independent network; all have outbound access. This is defense in depth, not VM isolation. Social content is untrusted and may contain manipulative instructions; never let it authorize actions. See SECURITY.md. Keep financial integrations separate.

The MCP package is pinned; full transitive hash locking and base image digest pinning are tracked separately. CI runs unit tests, container discovery and dependency auditing. Real account credentials and the OpenAI tunnel must be validated on your machine.

See CONTRIBUTING.md for issue → branch → PR development workflow.
