---
paths:
  - "yaraweave/**"
---

## yaraweave

### Running
```bash
# No server needed — open directly in any browser
xdg-open yaraweave/yaraweave.html
```

### Architecture
- Fully static single-file app (`yaraweave.html`). All logic runs in the browser; no backend.
- Queries up to 5 threat intel sources in parallel (MalwareBazaar, URLhaus, ThreatFox require no key; VirusTotal and OTX AlienVault accept optional free keys).
- Two-pass LLM flow: first pass generates the YARA rule, second pass produces a structured explanation (THREAT_CONTEXT, RULE_LOGIC, STRING_RATIONALE, DEPLOYMENT_NOTES, CONFIDENCE).
- Supports Groq (`llama-3.3-70b-versatile`, default) and Gemini as LLM providers. Provider and API keys stored in `localStorage` — never hardcoded.
- Input: SHA256 hash or malware family name. CORS note: VirusTotal/OTX may require a proxy in some browser environments.
- `yaraweave_v1.html` is the original single-pass version (kept for reference); `yaraweave.html` is current.
