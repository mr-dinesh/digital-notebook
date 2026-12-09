---
paths:
  - "ciso_articulator/**"
---

## ciso_articulator

### Running
```bash
cd ciso_articulator
python3 -m venv venv && source venv/bin/activate
pip install -r requirements.txt
cp .env.example .env   # then fill in GOOGLE_API_KEY
python app.py   # runs on http://localhost:5002
```

### Architecture
- `app.py`: Flask app with two routes. `GET /api/scenarios/<mode>` serves scenarios from `scenarios.json` for the selected mode (`daily_drill`, `interview_prep`, `cv_interrogation`). `POST /api/coach` takes scenario, context, and user response, sends a structured prompt to `gemini-2.0-flash`, returns fixed-format coaching (what worked / what to fix / rewrite opening).
- App runs without a key (scenarios and timer work), but `/api/coach` returns 500 if `GOOGLE_API_KEY` is missing.
