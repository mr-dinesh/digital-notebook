---
paths:
  - "StreamingServer/**"
---

## StreamingServer (radiostack)

### Running
```bash
cd StreamingServer/radiostack
docker compose up -d
docker compose logs -f liquidsoap   # debug audio issues
docker compose logs -f icecast
docker compose restart liquidsoap   # apply .liq config changes
docker compose down
```

Shortcut: `radio up|down|status|now|skip|play [name]|toggle` (`scripts/radio.sh`, symlinked to `~/.local/bin/radio`; "Home Radio" desktop icon runs `toggle`). `up` re-applies the icecast.xml read ACL if missing, waits for `/stream` to serve `audio/mpeg`, and prints the LAN and Tailscale listen URLs. `play <name>` rewrites the playlist line in `radio.liq` and restarts Liquidsoap. `toggle` holds a `flock` on `$XDG_RUNTIME_DIR/radio-toggle.lock`, so a second icon click while the first is still starting is ignored. Without the lock, the second click saw the stream live and stopped it again. Use `radio up` in scripts, since it only ever starts. It manages icecast, liquidsoap and navidrome, the whole stack (the Node.js web admin UI was removed 2026-11-13; `radio` replaces it).

### Endpoints
| Service | URL |
|---|---|
| Raw stream | http://localhost:8000/stream |
| Icecast admin | http://localhost:8000/admin |
| Navidrome (music indexer) | http://localhost:4533 |
| Liquidsoap telnet | localhost:1234 |

### Architecture
- **Liquidsoap** (`liquidsoap/radio.liq`): reads one playlist (currently `/playlists/Sivers.m3u`, Derek Sivers' free tracks in `~/Music-Sivers`, mounted at `/sivers` in Liquidsoap only so Navidrome doesn't index them; `default.m3u` is the original mix), shuffled, normalizes audio, encodes MP3 128 kbps, streams to Icecast. Reloads playlist every 10 seconds. Exposes telnet on port 1234 for runtime control. Paths inside `.m3u` files must use the Docker container path (`/music/filename.mp3`), not the host path.
- **Icecast** (`icecast/icecast.xml`): receives stream from Liquidsoap, serves to listeners on `/stream` mount. Max 25 clients, 5 sources.
- **Navidrome**: music library indexer with Subsonic-compatible API (auto-indexes `/music` volume).
- All services communicate over Docker bridge network `radionet`.
- Music files are mounted from `/home/tester/Music` on the host into all relevant containers. Remote listening is over Tailscale only (no port forwarding, no dynamic DNS).

### Credentials
Secrets live in `radiostack/.env` (gitignored) — nothing is hardcoded in the configs.

```bash
cd StreamingServer/radiostack
cp .env.example .env          # then fill in with: openssl rand -base64 24
./scripts/gen-icecast-config.sh   # renders icecast/icecast.xml from the template
docker compose up -d
```

- `icecast/icecast.xml.template` is the committed source; `icecast/icecast.xml` is generated (mode 600, gitignored). Re-run the script after any `.env` change.
- Icecast in the container runs as uid 101 (`icecast2` in `moul/icecast`), so mode 600 alone makes it exit with `Permission denied` / `XML config parsing error`. The script adds a read ACL for that uid (`setfacl -m u:101:r`, needs the `acl` package); override with `ICECAST_CONTAINER_UID` if the image changes. On this host uid 101 is `uuidd`.
- `radio.liq` reads `ICECAST_SOURCE_PASSWORD` from the environment via `environment.get()` and shuts down if it's empty. Docker Compose passes it through from `.env` and fails fast if unset.
- Values must not contain `&`, `<`, or `>` — they land in XML text nodes unescaped. The generator rejects them.
