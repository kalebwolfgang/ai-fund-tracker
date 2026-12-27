"""Temporary: reads all of 2026's headlines again with the 315 trends, up to where the live collector stands."""
import csv, datetime as dt, json, os, shutil
from concurrent.futures import ProcessPoolExecutor
from collector import headlines as H
OUT = "refill_out"
if __name__ == "__main__":
    state = json.load(open(H.STATE)); through = H._time(state["through"])
    t = dt.datetime.combine(dt.date(2026, 1, 1), dt.time(), H.ET).astimezone(H.UTC); times = []
    while t <= through:
        times.append(t); t += H.STEP
    match, book, gone = H.Matcher(), H.Book(OUT, H._iso(dt.datetime.now(H.UTC))), []
    with ProcessPoolExecutor(16) as p:
        for at, rows, err in p.map(H.gdelt_file, times, chunksize=8):
            if rows is None: gone.append(f"{H._iso(at)} {err}")
            for o, title, link, orgs in rows or (): book.add(match, at, o, title, link, orgs, "gdelt")
    print(len(times), "files,", len(gone), "missing", gone[:40])
    old, feeds, seen = {}, {}, {}
    for a, _, fs in os.walk(os.path.join(H.FOLDER, "stories")):
        for f in fs:
            for r in H._read(os.path.join(a, f)):
                old[r["outlet"], r["link"]] = r["collected_at"]
                if r["source"] == "feed": feeds[r["outlet"], r["link"]] = r
    for r in sorted(feeds.values(), key=lambda r: r["time_utc"]): book.add(match, H._time(r["time_utc"]), r["outlet"], r["headline"], r["link"], [], "feed")
    for o, (handle, hosts) in H.ACCOUNTS.items():
        rows, err = H.read_posts(handle, H._time(H.POSTS_FROM), hosts); newest = H._time(state["accounts"][o]["newest"])
        assert rows, (o, err)
        rows = [r for r in rows if r[0] <= newest]; print(o, len(rows), "posts")
        for w, h, l, source in rows: book.add(match, w, o, h, l, [], source)
    print(book.save(), "stories saved")
    for a, _, fs in os.walk(os.path.join(OUT, "stories")):          # when we first had it stays as it was
        for f in fs:
            p = os.path.join(a, f); rows = H._read(p)
            for r in rows: r["collected_at"] = old.get((r["outlet"], r["link"]), r["collected_at"])
            H._write(p, H.STORY, [[r[c] for c in H.STORY] for r in rows])
    for a, _, fs in os.walk(os.path.join(H.FOLDER, "counts")):      # feeds only list the last days, so their daily totals stay as they were
        for f in fs:
            q = os.path.join(OUT, os.path.relpath(os.path.join(a, f), H.FOLDER)); rows = {(r["outlet"], r["source"], r["trend"]): [int(r[c] or 0) for c in H.COUNT[4:]] for r in H._read(q)}
            for r in H._read(os.path.join(a, f)):
                if r["source"] == "feed" and not r["trend"]: rows[r["outlet"], "feed", ""] = [0, 0, 0, int(r["all_stories"])]
            H._write(q, H.COUNT, [[f[:10], *k, *v] for k, v in sorted(rows.items())])
