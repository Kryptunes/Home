# kxbrain Agent Terminal

Dockerized browser terminal for agent operations on kxbrain.

The service listens on host-local `127.0.0.1:7682`. The existing HTTPS nginx wrapper exposes it on:

- `https://192.168.50.213:7683`
- `https://100.94.46.2:7683`

The terminal starts in `/workspace/kxbrain-host/kxbrain`, which is the mounted host path `/home/kxplorer/kxbrain`.

## Deploy

```bash
bash ~/kxbrain/scripts/agent-terminal.sh up
```

The script creates `~/docker/agent-terminal/.env` if missing. Do not commit that file.

## Operations

```bash
bash ~/kxbrain/scripts/agent-terminal.sh status
bash ~/kxbrain/scripts/agent-terminal.sh logs
bash ~/kxbrain/scripts/agent-terminal.sh down
bash ~/kxbrain/scripts/agent-terminal.sh password
```

## Guardrails

- Keep this as a controlled admin surface, not a public app.
- Do not store terminal credentials in Obsidian or git.
- Use the mounted host filesystem intentionally; this terminal can control Docker through `/var/run/docker.sock`.
