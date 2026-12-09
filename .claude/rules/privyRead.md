---
paths:
  - "privyRead/**"
---

## privyRead

For a full step-by-step deployment walkthrough, see `privyRead/privyread-deploy.md`.

### Deploying
```bash
# Step 1: deploy the Worker
cd privyRead/privyread-worker
npm install   # @mozilla/readability + linkedom
wrangler deploy

# Step 2: update WORKER_URL constant in privyread-index.html to your Worker URL, then:
mkdir pages && cp ../privyread-index.html pages/index.html && cp ../privyread-manifest.json pages/manifest.json
wrangler pages deploy pages --project-name privyread
```

### Architecture
- Worker (`privyread-worker/worker.js`): fetches the target URL server-side, strips 29 tracking params (utm_*, fbclid, gclid, etc.), follows redirects (≤5 hops), runs Mozilla Readability + linkedom to extract clean article HTML.
- Requires `compatibility_flags = ["nodejs_compat"]` in `wrangler.toml` (uses Node.js APIs).
- Frontend (`privyread-index.html`): PWA. `privyread-manifest.json` registers an Android share target so links shared from other apps open directly in PrivyRead.
- Install on Android: open the Pages URL in Brave/Chrome → menu → "Add to Home Screen".
