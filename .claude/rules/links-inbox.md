---
paths:
  - "links-inbox/**"
---

## links-inbox

### Deploying
```bash
cd links-inbox
wrangler deploy        # https://links-inbox.mrdinesh.workers.dev
wrangler dev --local   # needs .dev.vars with ADMIN_PASSWORD (gitignored)
```

### Architecture
- `worker.js` serves `/api/*`; `public/` (static assets) is the installable PWA whose manifest `share_target` puts "Links" in the Android share sheet.
- Shares are queued in KV `LINKS` as `q:<IST date>:<ms>-<rand>`. Cron `0 18 * * *` (23:30 IST) commits each date's queue to `digital-journal` as `content/links/<date>.md` via the GitHub contents API, authored as M R Dinesh (noreply). The queue is deleted only after the commit succeeds. **Publish now** in the app does the same on demand.
- Secrets: `ADMIN_PASSWORD` (Bearer auth; fails closed if unset) and `GITHUB_TOKEN` (fine-grained PAT, digital-journal only, Contents RW).
- Titles and notes are HTML- and Markdown-escaped because the blog has goldmark `unsafe = true`.
- `compatibility_date` is 2026-04-22, the newest that wrangler 4.83 accepted. Since 2026-12-06 the lab box runs wrangler 4.171 on Node 24 (Node 20 is gone; wrangler ≥ 4.87 needs Node 22+), so newer dates work locally too.
- `public/index.html` loads `style.css?v=<date>` and `app.js?v=<date>`. **Bump the date (add `-2` for a second deploy that day) whenever either file changes**, or the installed PWA keeps serving its cached copy.
