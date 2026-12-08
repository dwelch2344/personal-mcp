# Prepare the local runtime

Run commands from the repository root. This runbook prepares the machine; it
does not authenticate accounts or configure a tunnel/service manager.

## Inspect first

```sh
git status --short --branch
python3 --version
docker --version
docker compose version
docker info --format '{{.ServerVersion}}'
```

Python must be 3.11 or newer and Docker Compose at least 2.30. The Docker daemon
must be running. If Docker is installed but stopped, have the user start their
existing Docker Desktop or Colima environment. Do not replace their Docker
context, grant a container Docker socket access, or expose inbound ports.

On macOS, `/usr/bin/python3` may be too old. Check for an existing supported
interpreter such as `python3.12`. If none exists, install a supported Python in
a user-owned location using a verified distribution and an explicitly selected
version. An agent can keep tooling and runtime downloads under ignored `.local/`.
Do not change ownership of another user's Homebrew installation, modify system
Python, or run an unreviewed remote installation script.

## Prepare an environment

If `.venv` already exists, inspect its interpreter version and reuse it when
compatible. Do not overwrite an existing environment without checking its use.
For a fresh environment with an installed Python 3.12:

```sh
python3.12 -m venv .venv
. .venv/bin/activate
python --version
python -m pip install -r requirements.txt
python -m unittest discover -s tests -v
```

Replace `python3.12` with the absolute path to a supported interpreter if needed.
An environment created without pip can install the same requirements with its
existing package manager. Do not upgrade project dependencies as part of setup.
The repository pins MCP directly; full dependency/image pinning is a separate
tracked hardening task, so do not describe the current build as fully locked.

## Create the disabled defaults and build

```sh
. .venv/bin/activate
./scripts/setup.sh
git check-ignore accounts.toml .env.bluesky_personal .env.mastodon_personal
chmod 600 accounts.toml .env.bluesky_personal .env.mastodon_personal
```

setup.sh preserves existing files. On a fresh checkout both default accounts
are disabled. If local configuration already exists, inspect which aliases are
enabled before using it; do not start or reconfigure unrelated accounts.
Check `.dockerignore` also excludes `.env*` except credential-free examples.
Build context must exclude `.local/`, `.venv/`, and private configuration.

An MCP client or tunnel launched outside the activated shell needs the supported
Python on PATH too. For this machine, the setup agent may prepare an ignored
`.local/mcp-stdio.sh` containing:

```sh
#!/bin/sh
set -eu
export PATH="/ABSOLUTE/REPO/PATH/.venv/bin:$PATH"
exec "/ABSOLUTE/REPO/PATH/scripts/mcp-stdio.sh"
```

Replace the path placeholders locally and `chmod 700 .local/mcp-stdio.sh`.
Do not add credentials to this wrapper. Use its absolute path as the client's
stdio command. The wrapper path is host-specific and must stay out of Git.

## Completion checkpoint

Report the interpreter version, Docker/Compose availability, unit-test result,
container build result, and whether private files are ignored with mode 600.
Then continue with [Bluesky](bluesky.md) or [Mastodon](mastodon.md).
Real accounts, browser client compatibility, tunnel connectivity, and restart
after reboot are separate checks; see [DEPLOY.md](../../DEPLOY.md).
