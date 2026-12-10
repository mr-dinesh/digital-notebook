---
paths:
  - "trivia-bot/**"
---

## trivia-bot

Telegram @dykIndiaTriviaBot: one **Hindi cinema** item twice a day (09:00 & 18:00 IST) from
Wikipedia "Did you know". Topic filter = bold article in a Hindi-cinema category; other industries
(Tamil/Telugu/…) and grim hooks skipped. Pool `data/pool.json` built by `build/pool.py` via
**category intersection** (Hindi-cinema articles ∩ DYK tracking category → hook from talk
`{{Article history}}` dykentry or the DYK nomination subpage). Amitabh Bachchan hooks queued first
(corpus has almost none). Switched from India/archive-crawl to Hindi/category-intersection
2026-12-10. Bot username still @dykIndiaTriviaBot (rename deferred). ~33 hooks at launch.
