# AdGuard Home

Network-wide DNS and ad blocking. Every device on the LAN uses this for DNS.

- **DNS:** `192.168.68.58:53` (tcp + udp)
- **Admin UI:** `http://192.168.68.58:3002` (container port 3000)
- **Data:** `conf/` (settings, including the admin login) and `work/` (query log, stats). Both are gitignored.

## Careful

This is the network's DNS. If you restart, update or stop it, name lookups fail on every device until it's back. Do it when nobody minds, and keep it short:

```sh
docker compose pull && docker compose up -d
```

If it ever won't come back, point the router's DNS at a public resolver for the time being.
