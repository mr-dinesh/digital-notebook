---
paths:
  - "whatsapp_links/**"
---

## whatsapp_links

### Running
```bash
cd whatsapp_links
python3 -m venv venv && source venv/bin/activate
pip install -r requirements.txt

# Web UI (upload a WhatsApp export .zip via browser)
python app.py   # runs on http://localhost:5001

# CLI (uses default ZIP path, or pass an explicit path)
python extract_links.py
python extract_links.py "/path/to/WhatsApp Chat with X.zip"
```

### Architecture
- `app.py`: Flask web UI. Upload a WhatsApp export `.zip` → parse → display categorized links → download Excel. Runs on port 5001. Temp files stored under `/tmp/whatsapp_links_ui/`; session-keyed by UUID.
- `extract_links.py`: core parsing logic. Reads a WhatsApp export ZIP directly (default path: `/home/tester/Desktop/WhatsApp Chat with Clear Writing Community.zip`). Parses message boundaries for Android/iOS and 12h/24h formats, extracts and deduplicates URLs, categorizes by domain (YouTube, Instagram, Google Docs, etc.), writes `whatsapp_links.xlsx` to Desktop.
- No Google Drive or OAuth dependency — WhatsApp export ZIP must be obtained manually from the phone.
