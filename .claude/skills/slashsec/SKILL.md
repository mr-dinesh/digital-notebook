---
name: slashsec
description: SlashSec infosec RSS dashboard (separate repo at /home/tester/Desktop/repos/SlashSec_style-Infosec-RSS-Dashboard) - deploy and architecture. Use when working on slashsec.
---

## slashsec

Lives in a separate repo at `/home/tester/Desktop/repos/SlashSec_style-Infosec-RSS-Dashboard/`.

### Deploying
```bash
cd /home/tester/Desktop/repos/SlashSec_style-Infosec-RSS-Dashboard
wrangler deploy   # deploys to https://slashsec.mrdinesh.workers.dev
wrangler dev      # local dev at http://localhost:8787
```

### Architecture
- Single Cloudflare Worker (`worker.js`) serving the full UI and all API routes.
- `POST /fetch` — server-side RSS proxy; allowlisted to 7 domains (isc.sans.edu, schneier.com, krebsonsecurity.com, bleepingcomputer.com, feedburner.com, this.weekinsecurity.com, techcrunch.com).
- `POST /groq` — runs AI summarisation via Workers AI (`@cf/meta/llama-3.1-8b-instruct`) using the `[ai]` binding; no external API key needed.
- No secrets required — `[ai]` binding in `wrangler.toml` handles auth automatically.
- `SlashSec_Dashboard.html` is the canonical HTML source; the inlined copy in `worker.js` is kept in sync manually.
