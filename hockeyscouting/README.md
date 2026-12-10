# Hockey scouting board

Wittenberg men's hockey recruiting board, served on the LAN.

- **URL:** `http://192.168.68.58:8095`
- **Source:** github.com/Pacriptct/hockeyscouting, cloned into `repo/` (gitignored)

## How it fits together

1. A **GitHub Actions** job in the hockeyscouting repo scrapes the leagues every morning and commits `site/data/prospects.json`.
2. **`hockeyscouting-sync`** (alpine/git) runs `git pull --ff-only` hourly, so `repo/` stays current.
3. **`hockeyscouting`** (nginx) serves `repo/site`, using `nginx.conf`, and proxies `/api/` to the API.
4. **`hockeyscouting-api`** (`api/server.py`, Python standard library only) stores statuses, notes and templates on the board at `GET/PUT /api/state`, so every device sees the same thing.
   - Updates are merged per player by timestamp, so two devices can't overwrite each other.
   - State is in `data/state.json`, plus one dated copy per day, with the last 14 kept.
   - If the API is down, the site falls back to the browser's local storage.

## If the board looks stale

- Check the latest Actions run in the hockeyscouting repo.
- Check `docker logs hockeyscouting-sync`. It prints the date after each successful pull.
