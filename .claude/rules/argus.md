---
paths:
  - "argus/**"
---

## argus

### Deploying
```bash
cd argus
npm install -g wrangler   # if not already installed
wrangler deploy           # deploys to Cloudflare Workers
wrangler dev              # local dev at http://localhost:8787
```

### Architecture
- Single Cloudflare Worker (`worker.js`) that both serves the UI and handles API routes.
- `POST /fetch` — proxies article URLs server-side to avoid CORS issues, returns cleaned text.
- `POST /analyse` — calls Groq API (`llama-3.3-70b-versatile`).
- Requires `GROQ_API_KEY` Wrangler secret (`wrangler secret put GROQ_API_KEY`). No `[ai]` binding needed.
- Rate limiting via KV: `RATE_LIMIT` KV namespace (configured in `wrangler.toml`) enforces 20 req/90 s on `/fetch` and 10 req/90 s on `/analyse` per IP. If `RATE_LIMIT` binding is absent, rate limiting is silently skipped.
