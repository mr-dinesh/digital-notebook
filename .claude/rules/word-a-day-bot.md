---
paths:
  - "word-a-day-bot/**"
---

## word-a-day-bot

The Cloudflare Worker is still named `trivia-bot`.

Telegram @dykIndiaTriviaBot: one unusual **word of the day** at 09:00 IST (meaning, origin, usage,
two examples). Entries are hand-written in `data/words.json` (55 at launch, 2026-12-22); compare new
origins with Wiktionary. Random order, each sent once; `wrangler deploy` after adding words. The vivo
Today page reads `/recent`. Replaced the Hindi cinema trivia (git history).
