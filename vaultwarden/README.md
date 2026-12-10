# Vaultwarden

Self-hosted password manager that works with the official Bitwarden apps and browser extensions.

- **URL:** `https://vault.<tailnet>.ts.net` (tailnet only, real HTTPS through the Tailscale sidecar)
- **LAN fallback:** `http://192.168.68.58:8080`. Plain HTTP, so the web vault won't fully work here; use the Tailscale URL.
- **Data:** `data/` holds the vault database and attachments. It's gitignored and is the most important thing to keep backed up.

## Containers

| Container | Role |
|---|---|
| `vaultwarden` | The server |
| `vaultwarden-ts` | Tailscale sidecar: joins the tailnet as `vault` and serves HTTPS, with Funnel off. Its serve settings are in `ts-config/serve.json`, and its identity is in `ts-state/` (gitignored). |

## .env

See `.env.example`:

- `TS_AUTHKEY`: a one-time Tailscale auth key, needed only on first start
- `VAULT_DOMAIN`: the full `https://vault.<tailnet>.ts.net` URL
- `SIGNUPS_ALLOWED`: `true` only while creating an account, then set it back to `false` and run `docker compose up -d`

Signups are currently closed.
