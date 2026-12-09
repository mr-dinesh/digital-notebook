---
paths:
  - "juicesec/**"
---

## juicesec

### Deploying
```bash
cd juicesec
npm install -g wrangler   # if not already installed
wrangler deploy           # deploys to Cloudflare Workers
wrangler dev              # local dev at http://localhost:8787
```

### Architecture
- Single Cloudflare Worker (`worker.js`) serving the full app at `GET /` and a tutor endpoint at `POST /tutor`.
- `POST /tutor` — proxies challenge context + user question to Workers AI (`@cf/meta/llama-3.1-8b-instruct`). Two modes: `hint` (Socratic nudge) and `explain` (post-solve root cause + mitigation).
- Uses the `[ai]` binding in `wrangler.toml` — no external API key needed.
