# jarvis (ARGUS front door)

Tailscale front door for the **ARGUS** dashboard. The app itself runs on CT 101 (`192.168.68.122:7777`) and isn't in this repo. The folder still uses the dashboard's old name, JARVIS.

- **URL:** `https://jarvis.<tailnet>.ts.net` (tailnet only, Funnel off)
- `jarvis-ts` joins the tailnet as `jarvis`, serves HTTPS and proxies to CT 101 using `ts-config/serve.json`.
- Tailscale adds a `Tailscale-User-Login` header. ARGUS only accepts requests that come from this proxy and carry the allowed login.

## .env

- `TS_AUTHKEY`: a one-time auth key, needed only on first start. The node identity then lives in `ts-state/` (gitignored).

## If the dashboard is down

1. Is `jarvis-ts` running? Check with `docker compose ps` here.
2. Is the app running on CT 101? Its log is `~/.cache/jarvis.log` there.
