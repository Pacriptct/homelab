# Odyssey homelab

A single-node Proxmox homelab I use to learn security hands-on. I run real services on it, lock them down, watch them, and attack my own targets in an isolated range.

Everything in this repo is the live config: each folder is a Docker Compose stack, deployed from `/opt/stacks` on the Docker host.

**Highlights**

- **Zero internet exposure.** No port forwards, no public tunnels. Remote access goes through Tailscale only, and services get real HTTPS through per-service Tailscale sidecars.
- **Detection.** An [OpenCanary honeypot](honeypot/) with a custom alert relay turns any touch of a fake service into one push notification, so a full port scan is one alert, not fifty.
- **Vulnerability management.** A weekly [Trivy](https://github.com/aquasecurity/trivy) scan of every running image goes into a daily brief.
- **Secrets hygiene.** Secrets live in gitignored `.env` files, and [gitleaks](.github/workflows/gitleaks.yml) scans every push.
- **Least-privilege automation.** An AI ops assistant (ARGUS) manages the lab through a scoped Proxmox API token with hard-coded guardrails. It has no shell on the hypervisor.

## Architecture

```mermaid
flowchart LR
    phone["Phone / laptop<br/>(Tailscale)"] -->|tailnet only| sr["Tailscale<br/>subnet router"]
    phone -->|HTTPS, tailnet only| vts["vault sidecar"]
    phone -->|HTTPS, tailnet only| jts["dashboard sidecar"]

    subgraph host["Proxmox VE · odyssey · i7-6700 · 16 GB"]
        subgraph ct100["CT 100 · Docker"]
            adg["AdGuard Home<br/>DNS"]
            vw["Vaultwarden"]
            vts --> vw
            ntfy["ntfy<br/>push alerts"]
            canary["OpenCanary<br/>honeypot"] --> relay["alert relay"] --> ntfy
            kuma["Uptime Kuma"]
            mgmt["Portainer · Dockge"]
            hockey["Hockey board"]
        end
        subgraph ct101["CT 101 · ops"]
            argus["ARGUS dashboard<br/>+ hourly checks + Trivy"]
        end
        subgraph range["Isolated range (no gateway)"]
            kali["Kali VM"]
            targets["DVWA · Juice Shop"]
        end
    end

    sr --> ct100
    jts --> argus
    argus --> ntfy
    kali -.-> targets
```

## Services

| Stack | What it is | Security notes |
|---|---|---|
| [adguard](adguard/) | Network-wide DNS + ad/tracker blocking | DNS for the whole LAN |
| [vaultwarden](vaultwarden/) | Password manager (Bitwarden compatible) | Tailnet-only HTTPS sidecar, signups closed, `no-new-privileges` |
| [jarvis](jarvis/) | Front door for the ARGUS dashboard | Tailnet-only; the app checks the Tailscale identity header and the proxy's source IP |
| [ntfy](ntfy/) | Push notifications | `deny-all` by default, per-user tokens, write-only token for automation |
| [honeypot](honeypot/) | OpenCanary fake services + alert relay | Host networking for real source IPs, memory-capped |
| [uptime-kuma-odyssey](uptime-kuma-odyssey/) | Uptime monitoring | |
| [portainer](portainer/) · [dockge](dockge/) | Docker / Compose management | Socket access, so LAN only, behind strong passwords |
| [hockeyscouting](hockeyscouting/) | Recruiting board for a college hockey team | Read-only site mount, small state API |

## Security design

**Network**
- Nothing is published to the internet. Remote access is Tailscale, using a subnet router for LAN services and dedicated sidecars (`tailscale serve`, Funnel off) for anything that needs HTTPS.
- Vulnerable practice targets run in a separate range with no default gateway. The target container refuses to start if it finds a route out.

**Identity and access**
- The ARGUS dashboard only trusts requests that come from its Tailscale proxy *and* carry the allowed Tailscale login.
- The ops assistant uses a Proxmox API token that can manage guests and snapshots but can't change the host, users or permissions.
- The assistant's guardrails are code, not prompts. Some actions are always denied (Tailscale changes, exposing services, firewall changes). Others always need human approval: deleting things, rollbacks, stopping guests, touching DNS, and `git push`.

**Detection and response**
- OpenCanary runs decoy services that all present one consistent fake server, so the banners don't give it away. Nothing legitimate talks to them, so any hit is high-signal. Which services and ports are live is kept out of this public repo on purpose.
- The relay groups events by source for 60 seconds, then rate-limits follow-ups. One scan becomes one readable alert with the services touched and any credentials tried.
- Hourly health checks alert on new problems, send reminders until they're fixed, and send a resolved notice afterwards.

**Vulnerability and change management**
- A weekly Trivy scan covers all running images, and the results feed the morning brief.
- Every change starts with a Proxmox snapshot (`pre-<change>-<date>`) and happens on a feature branch.
- Secrets never touch git: `.env` files are gitignored, every stack that needs secrets ships a `.env.example`, and gitleaks runs on every push.

## Lessons learned

- **Silent failures are the real enemy.** The nightly Proxmox backups had been failing for months because the backup storage was full, and nothing told me. That's why the hourly checks and alerting exist.
- **`localhost` isn't always 127.0.0.1.** In Alpine containers it resolved to IPv6, which broke health checks until I pinned them to `127.0.0.1`.
- **Alert fatigue is a design problem.** The first honeypot relay sent one notification per event. Grouping by source and rate-limiting made it something I actually read.
- **Guardrails belong in code.** Telling an AI assistant "don't do X" isn't enough. The rules that matter are enforced before a command runs, and the assistant can't edit them without approval.

## Roadmap

- [x] Honeypot with push alerts
- [x] Weekly container vulnerability scanning
- [x] Isolated attack range: Kali + DVWA + OWASP Juice Shop
- [ ] Wazuh SIEM / host intrusion detection
- [ ] CrowdSec
- [ ] Suricata / Zeek network monitoring
- [ ] Active Directory lab for attack and defense practice
- [ ] Authentik SSO and an internal CA (step-ca)

## Running it

```sh
cd <stack>
cp .env.example .env   # if the stack has one, then fill it in
docker compose up -d
```

Each stack's README covers its ports, data and quirks. App data folders are gitignored and backed up with the LXC by Proxmox.

### Port map (Docker host)

| Port | Used by |
|---|---|
| 53 tcp/udp | AdGuard DNS |
| 3001 | Uptime Kuma |
| 3002 | AdGuard admin |
| 5001 | Dockge |
| 8080 | Vaultwarden (LAN fallback) |
| 8090 | ntfy |
| 8095 | Hockey board |
| 9443 | Portainer |

The honeypot's ports aren't listed here. Check the private `honeypot/opencanary.conf` before picking a port for a new stack.

## Hardware

HP EliteDesk 800 G3 (i7-6700, 16 GB RAM, 2 TB SSD) running Proxmox VE. RAM is the real limit, so heavier labs run on demand.

## License

[MIT](LICENSE)
