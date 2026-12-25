"""Alarm: fails the run (GitHub then emails the repo owner) when data is going missing.

Fund sites only show their newest day, so a missed day is gone for good. This checks
the newest files on every run:
  - a fund is LATE when it has no file for the last trading day whose data should be in
    by now (a trading day's files are expected by 3pm Eastern the next trading day),
  - a file has the WRONG DAY when its stock prices are another day's in other companies'
    files (see collector/daycheck.py),
  - a day is LOST when a fund has files before and after it but none for it.
  - the paper trading stalled, crashed or shows an impossible score (collector/papercheck.py).
A lost day is reported once (data/status/alarms.csv), so the alarm doesn't repeat it.
Plain Python, no AI.
"""
import csv
import datetime as dt
import os
import sys
from collections import defaultdict
from zoneinfo import ZoneInfo

from collector import common, daycheck, papercheck
from collector.health import trading_days

LOG = os.path.join(common.DATA, "status", "alarms.csv")
DUE_HOUR = 15


def due_day(now):
    """The newest trading day whose holdings should be in hand at `now` (Eastern)."""
    d = now.date()
    if not (common.is_trading_day(d) and now.hour >= DUE_HOUR):
        d = common.previous_trading_day(d)       # the last trading day whose 3pm has passed
    return common.previous_trading_day(d)


def check(now):
    due = due_day(now).isoformat()
    late, lost = defaultdict(list), []
    with open(os.path.join(common.ROOT, "funds.csv"), encoding="utf-8") as f:
        funds = {r["ticker"]: r["company"] for r in csv.DictReader(f)}
    for fund, company in funds.items():
        folder = os.path.join(common.DATA, "holdings", fund)
        days = sorted(n[:10] for n in os.listdir(folder)) if os.path.isdir(folder) else []
        if not days or days[-1] < due:
            late[company].append(fund)
        if days:
            lost += [(fund, d) for d in trading_days(days[0], days[-1]) if d not in days]
    return due, late, lost


def main():
    due, late, lost = check(dt.datetime.now(ZoneInfo("America/New_York")))
    told = set()
    if os.path.exists(LOG):
        with open(LOG, encoding="utf-8") as f:
            told = {(r["fund"], r["day"]) for r in csv.DictReader(f)}
    for company, fs in sorted(late.items()):
        print(f"::error::LATE: {company} has no {due} file for {', '.join(fs)}")
    new = [x for x in lost if x not in told]
    for fund, d in new:
        print(f"::error::LOST: {fund} has no file for {d}")
    if new:
        first = not os.path.exists(LOG)
        with open(LOG, "a", newline="", encoding="utf-8") as f:
            w = csv.writer(f)
            if first:
                w.writerow(["noticed", "fund", "day"])
            w.writerows([common.COLLECTED_AT, a, b] for a, b in new)
    wrong = daycheck.wrong_days(due)
    for company, said, really, fs in wrong:
        print(f"::error::WRONG DAY: {company} files dated {said} hold {really}'s prices ({', '.join(fs)})")
    paper = papercheck.problems(due)
    for x in paper:
        print(f"::error::PAPER {x}")
    if late or new or wrong or paper:
        sys.exit(1)
    print(f"All funds have their {due} file; no lost days; paper trading is recording.")


if __name__ == "__main__":
    main()
