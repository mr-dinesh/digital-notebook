---
paths:
  - "npp_quotes/**"
---

## npp_quotes

### Running
```bash
cd npp_quotes
python extract.py                          # re-extract from npp_quotes_raw.txt
python extract.py path/to/other_raw.txt   # extract from a different source
```

- `npp_quotes_raw.txt` → `extract.py` → `npp_quotes.txt` (newlines rendered) + `quotes.json` (structured array).
- `quotes.json` format: `[{"author": "...", "quote": "..."}, ...]`, 247 entries.
- Data is already fully extracted; re-running `extract.py` is only needed if the source changes.
