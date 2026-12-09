---
paths:
  - "url-shortener/**"
---

## url-shortener

### Setup (run once)
```bash
cd url-shortener
# Create KV namespace and paste the IDs into wrangler.toml
wrangler kv namespace create URL_SHORTENER
wrangler kv namespace create URL_SHORTENER --preview
# Set admin password as a secret (prompted interactively)
wrangler secret put ADMIN_PASSWORD
```

### Deploying
```bash
cd url-shortener
wrangler deploy                              # worker → s.mrdee.in

# Admin UI: update WORKER_URL in admin/index.html, then:
mkdir -p pages && cp admin/index.html pages/index.html
wrangler pages deploy pages --project-name go-admin --branch main
```

### Architecture
- `worker.js`: handles all traffic at `s.mrdee.in`.
- Auth: `Authorization: Bearer <password>` header checked against `ADMIN_PASSWORD` secret (env var). Defaults to `"changeme"` if unset — always set the secret before deploying.
- KV namespace binding: `URL_SHORTENER` (configure IDs in `wrangler.toml` after `wrangler kv namespace create`).
- `admin/index.html`: single-file admin UI for Cloudflare Pages. Password stored in `sessionStorage` (cleared on tab close). Update the `WORKER_URL` constant before deploying.
