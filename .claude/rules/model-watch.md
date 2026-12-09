---
paths:
  - "model-watch/**"
---

## model-watch

Weekly check (`.github/workflows/model-watch.yml`, Mondays 09:00 IST, or run by hand from the Actions tab) that the AI models behind the live projects still exist.

- `model-watch/watch.json` lists every model per project and one live request per deployed AI endpoint. **Update it whenever a project changes models.**
- `check.py` (stdlib only) asks each provider's model list whether the model is still offered, flags any Workers AI model with a retirement date within 60 days, and probes the endpoints. A provider with no key set is skipped, not failed.
- On failure or upcoming retirement it opens or comments on one issue labelled `model-watch`; it closes that issue once everything passes.
- Repo secrets: `CLOUDFLARE_API_TOKEN` (Workers AI Read) + `CLOUDFLARE_ACCOUNT_ID`, `GROQ_API_KEY`, `GOOGLE_API_KEY`.
- Local run: `wrangler ai models --json > /tmp/wai.json && python3 model-watch/check.py --workers-catalog /tmp/wai.json`
