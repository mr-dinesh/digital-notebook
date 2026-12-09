---
paths:
  - "vivo-site/**"
---

## vivo-site

"Today" page served from the spare vivo phone (Termux + darkhttpd, tailnet only) · http://vivo:8080: quotes, Miniflux headlines + offline reader, HN Blackout, xkcd, and a Status tab (battery/temperature/uptime via Termux:API, day's Wi-Fi/mobile data from `/proc/net/dev`). Boot script `termux/start-site`; ship with `./deploy.sh` (pages) and `./push.sh` (single files), both over USB adb.
