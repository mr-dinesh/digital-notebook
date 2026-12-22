---
name: flight-fare-watch
description: Set up, run or retire a daily flight fare tracker (Google Flights via fast-flights, SQLite history, Telegram alert on price drops). Use when asked to watch or track flight prices for a route and date window.
---

# Flight fare watch

Ask for: origin, destination, departure window, trip lengths. Prices are 1 adult, economy, USD.

## Set up
    mkdir -p ~/flight-agent && cp <this skill>/scripts/flightwatch.py ~/flight-agent/
    python3 -m venv ~/flight-agent/.venv
    ~/flight-agent/.venv/bin/pip install fast-flights==3.1.0
    cd ~/flight-agent && .venv/bin/python -I flightwatch.py --from AAA --to BBB --start YYYY-MM-DD --end YYYY-MM-DD --quick

`--quick` must price at least one date pair before scheduling.

## Schedule
Copy `assets/flightwatch.{service,timer}` to `~/.config/systemd/user/`, fill in the route and dates, then
`systemctl --user daemon-reload && systemctl --user enable --now flightwatch.timer` (07:00 daily).

Alerts: a fare at least `--drop` USD (default 50) under the best on record, otherwise a Monday summary.

## Notes
- The fare is parsed from Google's aria-label text. "0/N date pairs priced" means the page or wording changed.
- "Best on record" is the minimum over the whole database, so use a new `--db` for each route.

## Retire
`systemctl --user disable --now flightwatch.timer`, then move `~/flight-agent` and the unit files to `~/archive/`.
