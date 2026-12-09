---
paths:
  - "kagga_bot/**"
---

## kagga_bot

### Running
```bash
cd kagga_bot
pip install requests beautifulsoup4
python scraper.py --resume                        # resume from checkpoint
python scraper.py --start 1 --end 945 --delay 1.5  # full run
```

- Checkpoint state persists in `scraper_checkpoint.json`.
- All 945 verses are already collected in `kagga_verses.py` (1.9 MB data file).
- Bot is live on Mastodon at `mastodon.social/@browncoolie`, posting twice daily.
