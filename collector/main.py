"""Daily collector: runs every company reader and writes a status report.

Run it with:  python -m collector.main
Run one company only:  python -m collector.main roundhill

If one company fails, the others still run. Problems are listed in
data/status/latest.json and data/status/history.csv.
"""

import csv
import datetime as dt
import importlib
import json
import os
import sys
import traceback

from collector import common

# Companies that are tested and switched on. Each one gets added here only
# after its reader has been tested with a real run.
ACTIVE = [
    "roundhill",
    # "wisdomtree",  # paused: Cloudflare blocks scripts (see DATA_SOURCES.md)
    # "globalx",     # paused: Vercel Security Checkpoint blocks scripts (see DATA_SOURCES.md)
    "kraneshares",
    "amplify",
    "alger",
    "franklin",
    "janus",
    "tcw",
    "troweprice",
    "baron",
    "goldman",
    "jpmorgan",
    "matthews",
    "blackrock",
    "fidelity",
    "firsttrust",
    "statestreet",
    "vaneck",
    "usglobal",
    "tema",
    "capitalgroup",
    "davis",
    "cohensteers",
    "virtus",
    "oakmark",
    "mfs",
    "madison",
    "guinness",
    "thrivent",
    "touchstone",
    "americanbeacon",
    "harbor",
    "hotchkis",
    "soundincome",
    "dana",
    "federated",   # after the others: it dates its file by their prices
    "inbox",       # data collected in a real browser (see collector/readers/inbox.py)
    # "invesco",    # paused: its data feed refuses requests from GitHub (HTTP 406, see DATA_SOURCES.md)
]


def main(only=None):
    started = dt.datetime.utcnow().strftime("%Y-%m-%d %H:%M UTC")
    results = {}
    for name in ACTIVE:
        if only and name not in only:
            continue
        try:
            module = importlib.import_module(f"collector.readers.{name}")
            report = module.run()
            results[name] = {"ok": not report.get("problems"), **report}
        except Exception as e:  # keep going no matter what one company does
            results[name] = {
                "ok": False,
                "error": f"{type(e).__name__}: {e}",
                "detail": traceback.format_exc(limit=3),
            }
        print(f"{name}: {'OK' if results[name]['ok'] else 'FAILED'}")
        print(json.dumps(results[name], indent=2, default=str))

    try:
        common.save_pages()
    except Exception as e:
        print(f"::warning::the fund pages' text could not be saved: {type(e).__name__}: {e}")

    # Give every new holdings line its master stock ID (see collector/ids.py).
    try:
        from collector import ids
        results["_stock_ids"] = {"ok": True, **ids.match_all()}
    except Exception as e:
        results["_stock_ids"] = {"ok": False, "error": f"{type(e).__name__}: {e}"}
    print("stock IDs:", json.dumps(results["_stock_ids"], default=str))

    status_dir = os.path.join(common.DATA, "status")
    os.makedirs(status_dir, exist_ok=True)
    with open(os.path.join(status_dir, "latest.json"), "w", encoding="utf-8") as f:
        json.dump({"run": started, "companies": results}, f, indent=2, default=str)

    hist = os.path.join(status_dir, "history.csv")
    new = not os.path.exists(hist)
    with open(hist, "a", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        if new:
            w.writerow(["run", "company", "ok", "error"])
        for name, r in results.items():
            w.writerow([started, name, r["ok"], r.get("error", "")])

    failed = [n for n, r in results.items() if not r["ok"]]
    print(f"\nDone. {len(results) - len(failed)} worked, {len(failed)} failed: {failed}")


if __name__ == "__main__":
    main(set(sys.argv[1:]) or None)
