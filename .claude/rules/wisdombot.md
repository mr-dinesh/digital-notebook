---
paths:
  - "wisdombot/**"
---

## wisdombot

### Running / deploying
```bash
cd wisdombot
python3 -I build/fetch.py /tmp/wisdom-raw         # Gutenberg + Wikisource (429s; ~15 min)
python3 -I build/split.py /tmp/wisdom-raw corpus   # passages, units, public/p/*.json shards
wrangler deploy                                    # https://wisdombot.mrdinesh.workers.dev
INGEST_TOKEN=... python3 -I build/ingest.py https://wisdombot.mrdinesh.workers.dev
```

### Architecture
- `worker.js`: `POST /tg` (Telegram webhook; `X-Telegram-Bot-Api-Secret-Token` + `ALLOWED_USER_IDS`, strangers ignored silently), `/health` (model-watch probe), `POST /admin/ingest` (Bearer `INGEST_TOKEN`; embeds units into Vectorize).
- **The model never writes quote text.** Query → `@cf/baai/bge-small-en-v1.5` → Vectorize `wisdombot-stoic` (384 dims, top 50, max 7 per author → 20 candidates) → `llama-3.3-70b-instruct-fp8-fast` (fallback `mistral-small-3.1-24b-instruct`) picks one candidate number and writes the `Do:` line → the Worker prints the stored text. Keep `model-watch/watch.json` in sync.
- Corpus: Long's Meditations (Gutenberg **15877**; #2680 is Casaubon), Long's Epictetus (10661), Gummere's Seneca Letters (Wikisource). Units are 1–2 sentences of 12–40 words (7,042 indexed), cut only at sentence boundaries. Units that lean on context (start with "For", "But", "This"…), questions and dialogue fragments are not indexed.
- Safety: `corpus/excluded.txt` plus the `HARMFUL` regex in `split.py` keep out passages that present suicide as a way out. A crisis message gets the Tele-MANAS helpline (14416) and no quote.
- Full passages for `/source` are static assets (`corpus/public/p/<shard>.json`), not KV: the free plan allows only 1,000 KV writes a day. KV `STATE` holds only the last question (1 h TTL) for `/more`.
- Secrets: `TELEGRAM_BOT_TOKEN`, `TELEGRAM_WEBHOOK_SECRET`, `ALLOWED_USER_IDS` (plural; a typo makes the bot silent), `INGEST_TOKEN`. Set them in a normal terminal; `wrangler secret put` prompts don't work through `!`.
- Replies only when asked: one quote + `Do:`; small talk gets a one-line nudge. The hourly mindfulness cron is off since 2026-12-06 (`crons = []` in `wrangler.toml`; deleting the block would leave the deployed cron running). Restore `"30 3-15 * * *"` to turn it back on.
