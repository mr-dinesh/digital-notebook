---
paths:
  - "rklaxman-bot/**"
---

## rklaxman-bot

### Running
```bash
cd rklaxman-bot
python3 bot.py --dry-run                     # today's post, nothing sent (live RSS)
python3 bot.py --dry-run --date 2026-10-24   # test a date; --no-news skips matching
```
Workflow `post.yml` posts daily at 09:00 IST (`dry_run` input for testing); live since 2026-12-02. GitHub's cron skipped 12-03 entirely and started other days ~8 h late, so the lab box also fires `gh workflow run` at 09:00 IST from the user timer `rklaxman-trigger.timer` (copy of the hn-blackout one, 2026-12-07); `data/posted.json` makes the extra runs skip. Runs before 08:00 IST exit without posting (`EARLIEST_HOUR`), since a delayed cron run past midnight posted the next day's item at 2 AM (2026-12-09). Secrets: `BSKY_HANDLE`, `BSKY_APP_PASSWORD` (app password). Mastodon is optional: setting `MASTODON_ACCESS_TOKEN` (+ `MASTODON_INSTANCE_URL`) makes it post there too; a failure on either platform fails the run.

### Architecture
- Daily order: dated "on this day" post (`data/posts.json`) → cartoon matched to a headline (`data/cartoons.json` + `news.py`) → rotating fact/quote/reading link. `data/posted.json` keys: `id`, `id@year`, `c<id>:<date>`; a cartoon rests 90 days.
- Posts are built as segments (text, link, tag) and measured per platform: Bluesky's limit is 300 graphemes, links display as their domain via facets, hashtags are live; Mastodon gets full URLs (500, links count 23). A cartoon whose caption won't fit goes out on Bluesky as a two-post thread (headline + caption, then description + source); one (the "in triplicate" factory) is skipped there.
- **No cartoon images, ever**: "You Said It" is copyright Bennett, Coleman until 2075. Posts give the headline + link, a description written for the bot, the caption as quoted by the source, and the source link.
- `news.py`: RSS from The Hindu, Indian Express (403 from GitHub runners, skipped), Mint, BBC India/World. Keyword match, no AI. CAPS keywords are case-sensitive; `GENERIC` words need a second hit; `SOMBRE` skips death/violence/disaster headlines (so flood headlines never match). After adding keywords, check matches against live headlines: single loose words mis-matched in testing (Gandhi→Rahul Gandhi, Iraq→OPEC, CPI→CPI(M)).

### Cartoon research (62 entries, 2026-12-02; the 11 PDF scans retired 2026-12-07)
- Verify every caption against its source before adding; record doubts in `note` (conflicting dates, quotes from memory, SBI-commissioned work).
- Useful sources: Live History India (E.P. Unny), Open "He Said It", Devadawson's essay (indianwritinginenglish.uohyd.ac.in), Sarkar in Karatoya (NBU PDF), New Internationalist 1973, The World (PRI), DAG, DNA (Padmanabhan), Gulf News, The Week.
- 11 entries come from the owner's scanned "Genius of Laxman" PDF (`url: null`, unverified against originals).
- Blocked (403): Deccan Herald, The Diplomat, Business Standard, Patrika, Moneylife, newsclick, magzter, Medium, passey.info. Don't cite fan blogs (yousaidit-rklaxman.blogspot) or Scribd book copies.
- Still uncovered: power cuts, trains, buses, hospitals, schools, garbage, pollution. Free online sources are exhausted; next step is the books (*Brushing Up the Years*, *The Best of Laxman*) or the Pune museum.
- Left out as risky for auto-matching: Partition "Traitors", Sikh-militancy toys, Ambedkar fence, motorcycle-burning "patriot".
