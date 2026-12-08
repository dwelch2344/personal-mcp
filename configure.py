"""Render isolated Compose services from operator-owned TOML (no secret values)."""
import json
import pathlib
import re
import tomllib

ROOT = pathlib.Path(__file__).resolve().parent
ALIAS = re.compile(r"[a-z][a-z0-9_]{0,23}")
TOOL = re.compile(r"[A-Za-z0-9_-]{1,38}")
DIGEST = re.compile(r"[^\s]+@sha256:[a-f0-9]{64}")
BUILTINS = {
    "bluesky": {"bluesky_author_feed", "bluesky_notifications", "bluesky_timeline", "bluesky_conversations", "bluesky_messages"},
    "mastodon": {"mastodon_notifications", "mastodon_home", "mastodon_conversations"},
}
HARDEN = {
    "user": "65532:65532", "read_only": True, "cap_drop": ["ALL"],
    "security_opt": ["no-new-privileges:true"],
    "tmpfs": ["/tmp:rw,noexec,nosuid,nodev,size=32m"],
    "pids_limit": 64, "mem_limit": "512m", "cpus": 0.75, "init": True,
}


def render(config, root=ROOT):
    accounts = config.get("accounts", {})
    services, networks, upstreams = {}, {}, {}
    for alias, spec in accounts.items():
        if not ALIAS.fullmatch(alias) or "__" in alias:
            raise ValueError("Invalid account alias")
        if not spec.get("enabled", False):
            continue
        provider = spec["provider"]
        tools = spec.get("tools", [])
        if not tools or len(set(tools)) != len(tools) or not all(TOOL.fullmatch(t) for t in tools):
            raise ValueError(f"{alias}: specify unique explicit tool allowlist")
        if provider in BUILTINS and not set(tools) <= BUILTINS[provider]:
            raise ValueError(f"{alias}: unsupported provider tool")
        envfile = spec["env_file"]
        if not re.fullmatch(r"\.env\.[a-zA-Z0-9_-]+", envfile) or not (root / envfile).is_file():
            raise ValueError(f"{alias}: missing account .env file")
        name, net = f"account_{alias}", f"net_{alias}"
        service = {**HARDEN, "env_file": [{"path": envfile, "format": "raw"}], "networks": [net], "restart": "unless-stopped"}
        port = 8000
        if provider in BUILTINS:
            service.update(build=".", command=["upstream", provider], environment={"MCP_ALLOWED_HOST": f"{name}:8000"})
        elif provider == "mcp":
            image = spec.get("image", "")
            if not DIGEST.fullmatch(image):
                raise ValueError(f"{alias}: custom images must be digest pinned")
            port = spec.get("port", 8000)
            if type(port) != int or not 1 <= port <= 65535:
                raise ValueError(f"{alias}: invalid port")
            service["image"] = image
        else:
            raise ValueError(f"{alias}: unknown provider")
        services[name] = service
        networks[net] = {}
        upstreams[alias] = {"url": f"http://{name}:{port}/mcp", "tools": tools}
    services["gateway"] = {
        **HARDEN, "build": ".", "command": ["gateway"],
        "profiles": ["gateway"], "stdin_open": True,
        "networks": list(networks) or ["default"],
        "volumes": ["./gateway.generated.json:/app/gateway.generated.json:ro"],
    }
    return {"services": services, "networks": networks}, upstreams


def main():
    config = tomllib.loads((ROOT / "accounts.toml").read_text())
    compose, upstreams = render(config)
    (ROOT / "compose.generated.json").write_text(json.dumps(compose, indent=2) + "\n")
    gateway = ROOT / "gateway.generated.json"
    gateway.write_text(json.dumps(upstreams, indent=2) + "\n")
    gateway.chmod(0o644)  # No secrets; readable by the non-root gateway UID.
    print(f"Configured {len(upstreams)} account(s).")


if __name__ == "__main__":
    main()
