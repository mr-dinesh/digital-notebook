---
paths:
  - "afl-masterclass/**"
---

## afl-masterclass

### Running
```bash
cd afl-masterclass
python3 -m http.server 8000   # then open http://localhost:8000/afl-masterclass.html
```

### Deploying (Cloudflare Pages)
```bash
wrangler pages deploy afl-masterclass --project-name afl-masterclass --branch main
```
Live at https://afl-masterclass.pages.dev

### Architecture
- Single HTML file (`afl-masterclass.html`), no build step, no dependencies.
