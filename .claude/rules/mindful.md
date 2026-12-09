---
paths:
  - "mindful/**"
---

## mindful

### Deploying
```bash
cd mindful
wrangler deploy   # Worker serves both the HTML and the API
```

### Architecture
- Single Cloudflare Worker (`worker.js`) embeds the full frontend HTML inline — no separate Pages deployment.
- D1 SQLite database binding `DB` (see `wrangler.toml` for `database_id`). Schema in `schema.sql`: one `checkins` table with `UNIQUE(date, slot) ON CONFLICT REPLACE`. Columns include `breath_chip`, `breath_custom`, `mind_chip`, `mind_custom`, and `shift` (for shift-work context tracking).
- Env vars: `MINDFUL_PIN` (optional — if set, all API calls require `X-Pin` header); `MINDFUL_PUBLIC_STATS` (optional — enables the public stats endpoint).
