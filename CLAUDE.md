# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Repository Overview

This monorepo lives at [github.com/mr-dinesh/digital-notebook](https://github.com/mr-dinesh/digital-notebook). Each project directory is its own git repo (own remote, if any). Per-project notes live in `.claude/rules/<project>.md` and load automatically when working on that project's files. Lab-box services (Miniflux, Obsidian voice notes, LMDE VM, lab-scripts), the mrdee.in blog and slashsec are skills: `lab-box-services`, `blog-digital-journal`, `slashsec`.

| Project | Purpose | Stack | GitHub |
|---|---|---|---|
| `APKanalysis/` | Android APK static security analysis | Python 3 + Flask | [Offline-APK-Analyzer](https://github.com/mr-dinesh/Offline-APK-Analyzer) |
| `kagga_bot/` | Kannada poetry scraper / Mastodon bot data | Python 3 + BeautifulSoup | [Kagga-Bot](https://github.com/mr-dinesh/Kagga-Bot) |
| `StreamingServer/` | Self-hosted personal radio server (`radiostack/`, `radio` command) | Docker, Liquidsoap, Icecast2, Navidrome | [home-media-player](https://github.com/mr-dinesh/home-media-player) |
| `WealthOfNationsReader/` | Password-protected LLM reader for The Wealth of Nations | Python 3 + Flask + Gemini | [Wealth_of_Nations_Reader_App](https://github.com/mr-dinesh/Wealth_of_Nations_Reader_App) |
| `whatsapp_links/` | WhatsApp export ZIP → categorized links → Excel | Python 3 + Flask | [link-archive](https://github.com/mr-dinesh/link-archive) |
| `ciso_articulator/` | Communication drill tool for security leaders | Python 3 + Flask + Gemini | [ciso-articulator](https://github.com/mr-dinesh/ciso-articulator) |
| `yaraweave/` | Browser-only YARA rule generator from threat intel feeds | Vanilla HTML/JS | [yaraweave](https://github.com/mr-dinesh/yaraweave) |
| `argus/` | Argument analysis (steelman/strawman/synthesis) · [live](https://argus-proxy.mrdinesh.workers.dev/) | Cloudflare Worker + Groq | [argus](https://github.com/mr-dinesh/argus) |
| `npp_quotes/` | 247 Notepad++ quotes → JSON/txt | Python 3 | [npp-quotes](https://github.com/mr-dinesh/npp-quotes) |
| `hn_blackout/` | Blackout poetry from HN headlines + daily social bot · [live](https://hn-blackout.pages.dev/) | CF Pages + Function + Workers AI | [hn-blackout](https://github.com/mr-dinesh/hn-blackout) |
| `juicesec/` | OWASP Top 10 lab with AI tutor · [live](https://juicesec.mrdinesh.workers.dev/) | CF Worker + Workers AI | [juicesec](https://github.com/mr-dinesh/juicesec) |
| `checklist/` | Personal essay (no code) | Markdown | — |
| `afl-masterclass/` | Interactive AFL++ tutorial · [live](https://afl-masterclass.pages.dev/) | Vanilla HTML/JS | [afl-masterclass](https://github.com/mr-dinesh/afl-masterclass) |
| `curl-fuzzer/` | Fuzzing harnesses for curl (CVE research) | C + AFL++ + ASAN | — |
| `bitwarden-fuzz/` | Fuzzing harnesses for Bitwarden components (own `.git`) | AFL++ + ASAN | — |
| `live-social-stream/` | Bluesky + Mastodon infosec keyword feed · [live](https://signal-feed-8pl.pages.dev/) | CF Worker + HTML/JS | [signal-live](https://github.com/mr-dinesh/signal-live) |
| `mindful/` | Mood/mindfulness check-in PWA | CF Worker + D1 | — |
| `privyRead/` | Article reader with tracker stripping · [live](https://privyread.pages.dev/) | CF Worker + Readability | — |
| `url-shortener/` | Short links at s.mrdee.in + admin UI · [live](https://s.mrdee.in/) | CF Worker + KV | — |
| `links-inbox/` | Phone share target → nightly links page on the blog · [live](https://mrdee.in/links/) | CF Worker + KV + PWA | [links-inbox](https://github.com/mr-dinesh/links-inbox) |
| `leaksite-india-monitor/` | India ransomware leak-site victim pull, 90-day window | Python 3 + DuckDB | — |
| `model-watch/` | Weekly check that every AI model the projects use still exists | Python 3 + GitHub Actions | — |
| `lab-scripts/` | Lab-box control scripts and ssh aliases (see `lab-box-services` skill) | Bash | [lab-scripts](https://github.com/mr-dinesh/lab-scripts) (private) |
| `lab-scripts/bin/ddgr` | Patched Debian ddgr 2.2 (DuckDuckGo CLI), symlinked into `~/.local/bin` ahead of `/usr/bin/ddgr`: bug + security fixes, keep-alive, current Chrome UA (header lists changes). "HTTP Error 202" = DDG IP block | Python 3 | upstream [jarun/ddgr](https://github.com/jarun/ddgr), release request #191 |
| `diwali-card/` | Animated Deepavali card · [live](https://s.mrdee.in/diwali) | Vanilla HTML/JS, CF Pages `diwali-2026` | [diwali-card](https://github.com/mr-dinesh/diwali-card) |
| `wisdombot/` | Private Telegram Stoic-quote bot | CF Worker + Workers AI + Vectorize | [wisdombot](https://github.com/mr-dinesh/wisdombot) (private) |
| `droidlab/` | Android app testing lab (see `droidlab/PLAN.md`) | Docker + emulator + MobSF + Frida | [droidlab](https://github.com/mr-dinesh/droidlab) (private) |
| `rklaxman-bot/` | Daily Bluesky post about R.K. Laxman ([@rklaxmanbot.bsky.social](https://bsky.app/profile/rklaxmanbot.bsky.social)) | Python 3 + GitHub Actions; `draw/` CF Worker | [rklaxman-bot](https://github.com/mr-dinesh/rklaxman-bot) (private) |
| `vivo-site/` | "Today" page served from the spare vivo phone · http://vivo:8080 | HTML/JS + Termux | [vivo-site](https://github.com/mr-dinesh/vivo-site) (private) |
| `word-a-day-bot/` | Telegram [@dykIndiaTriviaBot](https://t.me/dykIndiaTriviaBot), unusual word of the day, 09:00 IST | CF Worker + KV | [word-a-day-bot](https://github.com/mr-dinesh/word-a-day-bot) (private) |
| `patchsmith/` | Windows 10/11 updater: GUI + engine + Inno Setup installer · [releases](https://github.com/mr-dinesh/patchsmith/releases) · post at mrdee.in/notes/patchsmith-keep-windows-updated/ | PowerShell + Inno Setup | [patchsmith](https://github.com/mr-dinesh/patchsmith) |
| `social-post/` | `postimage IMAGE -t TEXT -a ALT` (symlinked in `~/.local/bin`): post one image to Mastodon, Bluesky and Tumblr. Loads `~/.config/social-post/env`, runs `post_image.py` in `~/.venvs/social-post`; `--dry-run` previews. Posts are public, so don't re-run an image already posted | Python 3 + requests | — (monorepo only) |
| `slashsec` ¹ | Slashdot-style infosec news dashboard · [live](https://slashsec.mrdinesh.workers.dev/) | CF Worker + Workers AI | [SlashSec...](https://github.com/mr-dinesh/SlashSec_style-Infosec-RSS-Dashboard) |

¹ separate repo, local path `/home/tester/Desktop/repos/SlashSec_style-Infosec-RSS-Dashboard/`.

### Standalone repos (not in this monorepo)

| Repo | Description | Local path |
|---|---|---|
| [digital-journal](https://github.com/mr-dinesh/digital-journal) | mrdee.in blog — Hugo/Congo, Cloudflare Pages (see `blog-digital-journal` skill) | `/home/tester/Desktop/repos/digital-journal/` |
| [SlashSec_style-Infosec-RSS-Dashboard](https://github.com/mr-dinesh/SlashSec_style-Infosec-RSS-Dashboard) | see `slashsec` row | `/home/tester/Desktop/repos/SlashSec_style-Infosec-RSS-Dashboard/` |
| [wodehouse-bot](https://github.com/mr-dinesh/wodehouse-bot) | P.G. Wodehouse quote bot posting to Bluesky twice daily | `/home/tester/Desktop/repos/wodehouse-bot/` |
| [Vibecoding001-PureLink_browser_addon](https://github.com/mr-dinesh/Vibecoding001-PureLink_browser_addon) | Browser extension for URL sanitisation | — |
| [Vibecoding_002_VIZMIX](https://github.com/mr-dinesh/Vibecoding_002_VIZMIX--Winamp-inspired-3D-audio-visualize) | Winamp-inspired 3D audio visualiser | — |
| [Vibecoding_003_Webscraping-Podcast](https://github.com/mr-dinesh/Vibecoding_003_Webscraping-Podcast-) | Think Fast Talk Smart podcast scraper | — |
| [Vibecoding-004-Interview-Simulator](https://github.com/mr-dinesh/Vibecoding-004-Interview-Simulator-Webapp) | Interview simulator and prep tool | — |
| [android-tab-tweak](https://github.com/mr-dinesh/android-tab-tweak) | Root Lenovo TB-X605LC for zRAM / memory pressure fix | — |
| [eie-recommendations](https://github.com/mr-dinesh/eie-recommendations) | EiE podcast book/music/article recommendations | — |
| [parliamentwatch](https://github.com/mr-dinesh/parliamentwatch) | Indian Parliamentary Committee report tracker | — |

## Cross-project notes

- Whenever a project changes AI models, update `model-watch/watch.json`.
- The lab box runs wrangler 4.171 on Node 24 (since 2026-12-06); older notes cap `compatibility_date` at 2026-04-22 because wrangler 4.83 did.
- Set Wrangler secrets in a normal terminal: `wrangler secret put` prompts don't work through `!`.

## Testing

No test suite exists in any project. There are no pytest, jest, or other test frameworks configured anywhere in this repo.
