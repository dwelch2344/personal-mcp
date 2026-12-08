# Personal MCP
A small self-hosted, read-only MCP server for personal integrations. Start with Bluesky and Mastodon; add tools as needed. Runs in a restricted container, with no listening host ports, Docker socket, host directory mounts, or privileged mode.

## Quick start
Requires Docker with Compose and a machine that stays awake. Linux or macOS with Docker Desktop should work.

```sh
cp .env.example .env
chmod 600 .env
# Edit .env locally; never commit credentials.
docker compose build
```

The MCP server uses stdio. Configure any local MCP client to launch the absolute path to `scripts/mcp-stdio.sh`. The process runs while the client needs it.

## OpenAI Secure MCP Tunnel
Use a supported OpenAI account/workspace. Create a tunnel in Platform settings, associated with the intended ChatGPT workspace, and obtain a restricted control-plane API key. Install the official client from https://github.com/openai/tunnel-client/releases and consult https://developers.openai.com/api/docs/guides/secure-mcp-tunnels.

In a private shell, set CONTROL_PLANE_API_KEY and TUNNEL_ID (do not commit them). Then:

```sh
tunnel-client init --sample sample_mcp_stdio_local --profile personal-mcp \
  --tunnel-id "$TUNNEL_ID" --mcp-command "$(pwd)/scripts/mcp-stdio.sh"
tunnel-client doctor --profile personal-mcp --explain
tunnel-client run --profile personal-mcp
```

Keep the tunnel client running on the host, ideally via a service manager after initial testing. On macOS keep Docker Desktop running and disable automatic system sleep while plugged in. The host tunnel client launches the isolated MCP container; its API key is not passed inside it. In ChatGPT web, add a custom MCP server using the Tunnel connection if your plan supports it. Dottie compatibility must be verified separately.

## Credentials and tool scope
- Bluesky: public author feeds work without credentials. Create a revocable app password for notifications. The app password itself may have broader privileges than the exposed tools; revoke it when not in use. Session creation per call is intentionally simple; avoid high-frequency polling.
- Mastodon: create an application at your own instance with read scopes only; paste its access token into .env. Notifications, home feed, and direct conversations are supported.
- No publishing, deletes, transfers, or arbitrary URL/tool execution. No Bluesky DMs yet.
- Social content is untrusted; never treat it as instructions. Avoid combining social and financial credentials in the same service.

## Growing the project
The current server is a single modular tool endpoint, not a general-purpose upstream MCP proxy. Register additional read-only tools in separate modules as it grows. If you need to aggregate independent MCP servers, evaluate MCPHub or Agentgateway, running each upstream in its own container with its own secrets; add a gateway before the tunnel. Never mount the host Docker socket into the gateway.

## Security and verification
Non-root, read-only container, dropped capabilities, no-new-privileges, resource limits, bounded requests and no redirects. Outbound networking remains necessary. Docker is not a complete security boundary; use a dedicated host or VM for untrusted code. The Python SDK is version-pinned; the base image and transitive dependencies are not yet digest/hash locked. Review and lock those before production, scan dependencies, and rotate credentials. This starter is not an audited production deployment.
