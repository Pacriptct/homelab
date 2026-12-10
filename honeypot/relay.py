"""Honeypot relay: watch the OpenCanary log and send one tidy ntfy alert per visitor.

Nothing legitimate ever talks to these fake services, so any touch is worth knowing about.
Events from the same source are gathered for a minute, then sent as one alert; after that a
source gets at most one follow-up per COOLDOWN seconds, so a full port scan is one alert, not fifty.
"""
import json, os, time, urllib.request
from collections import defaultdict

LOG = "/var/log/opencanary/opencanary.log"
URL = os.environ["NTFY_URL"].rstrip("/") + "/" + os.environ.get("NTFY_TOPIC", "homelab")
TOKEN = os.environ["NTFY_TOKEN"]
GATHER = 60
COOLDOWN = int(os.environ.get("COOLDOWN", 1800))
IGNORE = set(filter(None, os.environ.get("IGNORE_IPS", "").split(",")))
# Friendly names for common ports. Deliberately broad: which ports are actually live is set in the
# private opencanary.conf (gitignored), and this list doesn't give that away.
NAMES = {21: "FTP", 22: "SSH", 23: "Telnet", 25: "SMTP", 69: "TFTP", 80: "web", 110: "POP3", 123: "NTP",
         139: "NetBIOS", 143: "IMAP", 161: "SNMP", 389: "LDAP", 443: "HTTPS", 445: "SMB", 1433: "SQL Server",
         1521: "Oracle", 2049: "NFS", 2222: "SSH", 3306: "MySQL", 3389: "Remote Desktop", 5060: "SIP",
         5432: "PostgreSQL", 5900: "VNC", 6379: "Redis", 8080: "web", 8443: "HTTPS", 9200: "Elasticsearch",
         9418: "git", 11211: "Memcached", 27017: "MongoDB"}

pending = defaultdict(list)   # src -> [events]
last_sent = {}                # src -> time of last alert


def describe(src, events):
    ports = sorted({e.get("dst_port") for e in events if isinstance(e.get("dst_port"), int)})
    touched = ", ".join(NAMES.get(p, f"port {p}") for p in ports) or "unknown service"
    creds = []
    for e in events:
        ld = e.get("logdata") or {}
        user = ld.get("USERNAME") or ld.get("username")
        if user:
            pw = ld.get("PASSWORD") or ld.get("password") or ""
            creds.append(f"{user} / {pw}" if pw else str(user))
    body = [f"From {src}", f"Touched: {touched}", f"{len(events)} event{'s' * (len(events) != 1)}"]
    if creds:
        uniq = list(dict.fromkeys(creds))
        body.append(f"Login tries ({len(creds)}): " + "; ".join(uniq[:5]) + (" …" if len(uniq) > 5 else ""))
    body.append("Nothing real runs on these ports, so this is a scan, a curious device, or an intruder.")
    return "\n".join(body)


def send(src, events):
    req = urllib.request.Request(URL, data=describe(src, events).encode(), method="POST", headers={
        "Authorization": f"Bearer {TOKEN}", "Title": f"Honeypot tripped by {src}",
        "Priority": "4", "Tags": "rotating_light,honey_pot"})
    try:
        urllib.request.urlopen(req, timeout=10).read()
        print(f"alert sent for {src} ({len(events)} events)", flush=True)
    except Exception as ex:
        print(f"ntfy failed for {src}: {ex}", flush=True)


def handle(line):
    try:
        e = json.loads(line)
    except ValueError:
        return
    src = e.get("src_host") or ""
    if not src or e.get("logtype", 0) < 2000 or src in IGNORE or src.startswith("127."):
        return
    e["_seen"] = time.time()
    pending[src].append(e)


def flush():
    now = time.time()
    for src in list(pending):
        ev = pending[src]
        if now - ev[0]["_seen"] >= GATHER and now - last_sent.get(src, 0) >= COOLDOWN:
            send(src, ev)
            last_sent[src] = now
            del pending[src]


def main():
    while not os.path.exists(LOG):
        time.sleep(5)
    f = open(LOG)
    f.seek(0, os.SEEK_END)   # only new events; history stays in the log
    inode = os.fstat(f.fileno()).st_ino
    print("watching", LOG, flush=True)
    while True:
        line = f.readline()
        if line:
            handle(line)
            continue
        flush()
        time.sleep(2)
        try:
            if os.stat(LOG).st_ino != inode or os.path.getsize(LOG) < f.tell():  # rotated or truncated
                f = open(LOG)
                inode = os.fstat(f.fileno()).st_ino
        except FileNotFoundError:
            pass


if __name__ == "__main__":
    main()
