# Honeypot

[OpenCanary](https://github.com/thinkst/opencanary) decoy services on the LAN. Nothing legitimate ever talks to them, so any connection is high-signal and triggers a push alert.

**LAN only. Never port-forward these.**

## Design

- **The layout is private.** Which services run, and on which ports, is set in `opencanary.conf`. That file is gitignored, so this public repo shows how the honeypot works but not where it is. Start from `opencanary.conf.example`.
- **One believable persona.** Every decoy service tells the same story: one Linux file server with matching OS and software versions across its banners. Mixed signals, like Windows-only services next to a Linux SSH banner or decade-old versions next to current ones, are a classic giveaway that scanners and attackers fingerprint.
- **Real source addresses.** OpenCanary uses host networking, so alerts show who actually connected rather than a Docker bridge address.
- **Small footprint.** OpenCanary is capped at 256 MB and the relay at 64 MB.

## Containers

| Container | Role |
|---|---|
| `opencanary` | The decoy services. It reads `opencanary.conf` and writes JSON events to `logs/`. |
| `honeypot-relay` | `relay.py` follows the event log and sends one ntfy alert per visitor. It gathers a source's events for 60 seconds, then allows at most one follow-up per `COOLDOWN` (30 minutes by default), so a full port scan is one alert, not fifty. Each alert lists the services touched and any usernames and passwords tried. |

## .env

See `.env.example`:

- `NTFY_URL`, `NTFY_TOPIC`, `NTFY_TOKEN`: where alerts go
- `IGNORE_IPS` (optional): comma-separated addresses to ignore, such as scanners you run yourself
- `COOLDOWN` (optional): seconds between follow-up alerts for the same source

## Setting it up

```sh
cp opencanary.conf.example opencanary.conf   # then choose your services, ports and banners
cp .env.example .env                         # then fill in the ntfy details
docker compose up -d
```

To test it, connect to one of your decoy ports from another machine on the LAN. An alert should arrive in about a minute.
