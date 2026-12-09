---
paths:
  - "APKanalysis/**"
---

## APKanalysis

### Running
```bash
# v2 (preferred) — must run from Flask_App_files/ so Flask finds templates/
cd APKanalysis/Flask_App_files
python3 -m venv venv && source venv/bin/activate
pip install -r ../requirements.txt
python app.py   # runs on http://localhost:5000

# v1 (original — no Androguard dependency)
cd APKanalysis && python app.py
```

### Architecture
- `Flask_App_files/app.py` is the primary implementation (v2); root `app.py` is the older v1. The v1 does pure regex/ZIP parsing with no Androguard; v2 tries Androguard first and falls back to regex.
- Upload limit: 150 MB. Reports cached in-memory (`_report_cache`, max 10 entries).
- JADX decompiler binary is included at `APKanalysis/jadx/` but not yet integrated into the app (listed as a next step). For manual deep analysis after export:
  ```bash
  jadx -d src/ app.apk
  grep -r "onReceivedSslError" src/ --include="*.java" -A 5
  grep -r "MD5\|getInstance.*MD5" src/ --include="*.java"
  grep -r "trackAction" src/ --include="*.java" -A 3
  grep -r "DataCollectionLevel" src/ --include="*.java"
  ```
- `apk-analyzer-v2/` exists as scaffolding only (templates/uploads directories, no app.py yet) — a planned rewrite.
