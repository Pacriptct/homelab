# Portainer

Web UI for managing Docker on CT 100: containers, images, volumes, logs.

- **URL:** `https://192.168.68.58:9443` (self-signed certificate)
- **Data:** the Docker named volume `portainer_data` (not a folder in this repo)
- It mounts the Docker socket, so whoever logs in has full control of Docker. Keep the admin password in Vaultwarden.

Update with `docker compose pull && docker compose up -d`.
