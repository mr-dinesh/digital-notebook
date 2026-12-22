#!/usr/bin/env python3
"""Round-trip fare tracker (1 adult, economy, USD) for any route.
Fetches Google Flights pages via fast-flights, reads the fare from each result's
aria-label, keeps history in SQLite, and optionally alerts through a --notify command.
Usage: flightwatch.py --from AAA --to BBB --start YYYY-MM-DD --end YYYY-MM-DD [--quick]
(--quick = 3 date pairs, no alert, for testing). Use one --db file per route.
"""
import argparse, re, html, sqlite3, subprocess, sys, time, datetime as dt, os
import fast_flights as ff

def options():
    p = argparse.ArgumentParser(description="Track round-trip fares")
    day = dt.date.fromisoformat
    p.add_argument("--from", dest="src", required=True, help="airport code")
    p.add_argument("--to", dest="dst", required=True, help="airport code")
    p.add_argument("--start", type=day, required=True, help="first departure date")
    p.add_argument("--end", type=day, required=True, help="last departure date")
    p.add_argument("--step", type=int, default=3, help="check every Nth departure day")
    p.add_argument("--stays", default="14,21,28", help="trip lengths in days")
    p.add_argument("--max-stops", type=int, default=2)
    p.add_argument("--drop", type=int, default=50, help="USD drop that triggers an alert")
    p.add_argument("--db", default="fares.db")
    p.add_argument("--notify", help="command that takes the alert text as its argument")
    p.add_argument("--quick", action="store_true")
    return p.parse_args()

RX = re.compile(r"From (\d+) US dollars round trip total\. (Nonstop flight|(\d) stops? flight) with ([^.]+)\. Leaves .*? at ([\d:]+ [AP]M) on ([^,]+, \w+ \d+) and arrives .*? at ([\d:]+ [AP]M) on ([^,]+, \w+ \d+)\. Total duration ([^.]+)\.")

def search(a, dep, ret):
    q = ff.create_query(
        flights=[ff.FlightQuery(date=dep.isoformat(), from_airport=a.src, to_airport=a.dst, max_stops=a.max_stops),
                 ff.FlightQuery(date=ret.isoformat(), from_airport=a.dst, to_airport=a.src, max_stops=a.max_stops)],
        trip="round-trip", seat="economy", passengers=ff.Passengers(adults=1),
        currency="USD", language="en-US")
    page = ff.fetch_flights_html(q)
    out = []
    for lab in re.findall(r'aria-label="([^"]*round trip total[^"]*)"', page):
        m = RX.search(html.unescape(lab).replace(" ", " "))
        if m:
            price, kind, stops, airlines, dt1, d1, at, d2, dur = m.groups()
            out.append((int(price), int(stops or 0), airlines.strip(), dt1, dur))
    return out

def main():
    a = options()
    quick = a.quick
    stays = [int(x) for x in a.stays.split(",")]
    db = sqlite3.connect(a.db)
    db.execute("""create table if not exists fares(ts text, dep text, ret text, price int, stops int,
                  airlines text, dep_time text, duration text)""")
    pairs = []
    d = a.start
    while d <= a.end:
        for s in stays: pairs.append((d, d + dt.timedelta(days=s)))
        d += dt.timedelta(days=a.step)
    if quick: pairs = pairs[:3]
    prev = db.execute("select min(price) from fares").fetchone()[0]
    now = dt.datetime.now().isoformat(timespec="seconds")
    best = []
    for dep, ret in pairs:
        try:
            res = search(a, dep, ret)
        except Exception as e:
            print("skip", dep, ret, type(e).__name__, file=sys.stderr); time.sleep(10); continue
        for p, st, al, t, du in res:
            db.execute("insert into fares values(?,?,?,?,?,?,?,?)", (now, dep.isoformat(), ret.isoformat(), p, st, al, t, du))
        if res:
            b = min(res); best.append((b[0], dep, ret, b[1], b[2], b[4]))
        db.commit(); time.sleep(6)
    best.sort()
    print(f"{len(best)}/{len(pairs)} date pairs priced")
    for p, dep, ret, st, al, du in best[:5]:
        print(f"${p}  {dep} -> {ret}  {st} stop(s)  {al}  {du}")
    if quick or not best or not a.notify: return
    low = best[0]
    lines = [f"{a.src}⇄{a.dst} economy, 1 adult — cheapest this run:"]
    for p, dep, ret, st, al, du in best[:3]:
        lines.append(f"${p}: {dep:%a %d %b} → {ret:%a %d %b} ({st} stop, {al}, {du})")
    if prev is not None: lines.append(f"Previous best on record: ${prev}")
    if prev is None or low[0] <= prev - a.drop:
        subprocess.run([a.notify, "✈️ Fare drop!\n" + "\n".join(lines)])
    elif datetime_is_summary_day():
        subprocess.run([a.notify, "✈️ Weekly fare check\n" + "\n".join(lines)])

def datetime_is_summary_day():
    return dt.date.today().weekday() == 0  # Mondays

if __name__ == "__main__":
    main()
