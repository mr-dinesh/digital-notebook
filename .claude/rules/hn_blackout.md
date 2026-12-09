---
paths:
  - "hn_blackout/**"
---

## hn_blackout

### Running / deploying
```bash
cd hn_blackout
wrangler pages dev     # http://localhost:8788 — AI binding hits real Workers AI
wrangler pages deploy --project-name hn-blackout --branch main
```

### Architecture
- `site/blackout.html` is the UI; `site/index.html` is a meta-redirect shim to it. `wrangler.toml` sets `pages_build_output_dir = "site"`, so only `site/` and `functions/` are published. Keep bot files, README etc. out of `site/`. Pages answers unknown paths with `index.html` and a 200, so check content types, not status codes, when confirming a file isn't served.
- Fetches top 20 stories from the public HN Firebase API in the browser (no key needed).
- `functions/api/poem.js` (Pages Function): `POST /api/poem` with `{titles: [...]}` (1–30 strings, each capped at 300 chars). The prompt is built server-side, so the endpoint isn't a general LLM proxy. It calls Workers AI via the `AI` binding in `wrangler.toml`, trying `@cf/meta/llama-3.3-70b-instruct-fp8-fast` and then `@cf/mistralai/mistral-small-3.1-24b-instruct`, and returns `{title, poem: [words], model}`. Keep `model-watch/watch.json` in sync.
- Tokenizer splits each headline into word tokens; matcher finds poem words via exact → case-insensitive → strip-punctuation fallback.
- Non-selected words are blacked out with a CSS marker-stroke keyframe animation staggered over ~3.6 seconds.
- Throttle (30 s cooldown, 10/day) is client-side only, in `localStorage`. The endpoint has no server-side rate limit.
- **Daily bot**: `.github/workflows/post-poem.yml` (09:00 IST, with backup slots at 10:10 and 11:40 IST because GitHub delays or drops scheduled runs) runs `bot/post_poem.py`. GitHub's cron has started runs ~8 h late, so the lab box also fires `gh workflow run` at 09:00 IST from the user systemd timer `hn-blackout-trigger.timer` (`~/.config/systemd/user/`). A Cloudflare cron Worker replacement is drafted in `trigger/`, not yet deployed; it needs a `GH_DISPATCH_TOKEN` PAT (hn-blackout only, Actions RW). Checkout uses `ref: main` so a queued backup run sees the earlier run's `posted.json` commit and skips. It screenshots the live HN front page with Playwright Chromium (620px viewport, so HN's mobile layout fills the panel) and reads the headlines from that page, falling back to the API and a drawn panel. It then calls the live `/api/poem` and renders a 3-panel Pillow image (screenshot / blacked out / poem) with fonts vendored in `bot/fonts/`, and posts it to Bluesky (`BSKY_HANDLE`, `BSKY_APP_PASSWORD`; posts as @ishm0.bsky.social) and Mastodon (`MASTODON_ACCESS_TOKEN`, `MASTODON_INSTANCE_URL`; posts as @browncoolie@mastodon.social via its own "HN Blackout" app with write:statuses + write:media only, shared with KaggaBot). A platform is skipped if its secrets are unset. `--force --only mastodon` (or the workflow's `only` input) posts to one platform without repeating the other. It commits `bot/posted.json`, which makes a second same-day run skip (runs before 08:00 IST also skip, `EARLIEST_HOUR`, so a cron run delayed past midnight can't post the next day's poem) and keeps the schedule from being auto-disabled. Preview without posting: `pip install -r bot/requirements.txt && python -m playwright install chromium` once (system Chromium was removed 2026-11-30), then `python bot/post_poem.py --dry-run` → `bot/out/preview.png`, or run the workflow with the `dry_run` input, which uploads the image as an artifact. Pushes that touch `.github/workflows/` need SSH (`git push git@github.com:mr-dinesh/hn-blackout.git main`), because the `gh` token lacks the `workflow` scope.
