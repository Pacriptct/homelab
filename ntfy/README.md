# ntfy

Push notifications for the lab: ARGUS health checks, the morning brief, honeypot alerts and Trivy scans.

- **URL:** `http://192.168.68.58:8090` (LAN, or over Tailscale through the subnet router)
- **Topic:** `homelab`
- **Auth:** the default is `deny-all` and login is required. Users and tokens live in `data/auth.db`.
- **Data:** `data/` holds the message cache (72 hours), the auth database and attachments. It's gitignored.

## iPhone delivery

iOS needs Apple push to wake the app. This server sets `ntfy.sh` as its upstream, so ntfy.sh only ever gets a bare "poll" ping with a message id. The phone then fetches the real message from this server, and no content leaves the lab.

## Managing users

```sh
docker exec -it ntfy ntfy user list
docker exec -it ntfy ntfy user add <name>
docker exec -it ntfy ntfy access <name> homelab rw
docker exec -it ntfy ntfy token add <name>
```

## Sending a test

```sh
curl -H "Authorization: Bearer $NTFY_TOKEN" -d "test" http://192.168.68.58:8090/homelab
```
