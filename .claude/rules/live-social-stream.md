---
paths:
  - "live-social-stream/**"
---

## live-social-stream

### Deploying
```bash
cd live-social-stream
wrangler deploy   # deploys signal-proxy.worker.js (CORS proxy)

# Frontend: update the WORKER_URL constant in live-feed.html to your deployed Worker URL, then:
mkdir site && cp live-feed.html site/index.html
wrangler pages deploy site --project-name signal-feed --branch main
```
Live at https://signal-feed-8pl.pages.dev

### Architecture
- `live-feed.html`: vanilla JS frontend. Searches Bluesky (`api.bsky.app`) and Mastodon (`mastodon.social/infosec.exchange`) in parallel, deduplicates by post ID, merges by recency. Auto-refreshes every 20 seconds.
- `signal-proxy.worker.js`: allow-listed CORS proxy — only `api.bsky.app` and `mastodon.social` hostnames can be forwarded. Per-source error handling so one network failure doesn't blank the feed.
- Mastodon hashtag search works without auth; keyword search requires a Mastodon auth token added client-side.
