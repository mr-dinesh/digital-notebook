---
paths:
  - "WealthOfNationsReader/**"
---

## WealthOfNationsReader

### Running
```bash
cd WealthOfNationsReader
python3 -m venv venv && source venv/bin/activate
pip install -r requirements.txt
cp .env.example .env   # then fill in GOOGLE_API_KEY, SECRET_KEY, ACCESS_PASSWORD
python app.py   # runs on http://localhost:7842
```

### Deploying (Render.com)
`render.yaml` is pre-configured — uses `gunicorn app:app` as the start command (not `python app.py`). Set `GOOGLE_API_KEY` and `ACCESS_PASSWORD` as env vars in the Render dashboard; `SECRET_KEY` is auto-generated.

For a Cloudflare Tunnel instead, see `cloudflare/SETUP.md`.

### Architecture
- `app.py`: Flask app. Loads `book_data.json` once at startup into `BOOK_DATA` / `CHAPTER_INDEX`. All routes except `/login` and `/blog` require session auth (password set by `ACCESS_PASSWORD` env var).
- `book_data.json`: pre-parsed structured book data — **do not regenerate unless the source text changes**. Each entry has `id`, `book`, `title`, `short_title`, `paragraphs[]`.
- `parse_book.py`: one-time script that reads `wealth_of_nations_raw.txt` and produces `book_data.json`. Re-run only if the raw text or parsing logic changes.
- LLM calls use Google Gemini (`gemini-2.0-flash`) via `google-genai`. The `/api/ask` endpoint sends the full chapter context (truncated at 12 000 chars) + selected paragraph + question. `/api/summarize` truncates at 14 000 chars.
- API routes: `GET /api/chapters`, `GET /api/chapter/<id>`, `POST /api/ask`, `POST /api/summarize`.
