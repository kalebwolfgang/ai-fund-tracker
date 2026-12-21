"""Dated log of labels, so a later test can use the labels as they were at the time.

  data/labels/funds.csv          every change to funds.csv: funds added or removed, and any new
                                 bucket, style, theme or name, with the date
  data/labels/stock_themes.csv   every time a stock's theme label changes, with the date

Only changes are written, and rows are never rewritten: the label on a day is the last row
on or before it. Plain Python, no AI.
"""
import csv
import os

from collector import common

FOLDER = os.path.join(common.DATA, "labels")


def _log(name, columns, key, now, gone=None):
    """now: key -> value. Writes a row for each key whose value differs from its last row."""
    path = os.path.join(FOLDER, name)
    last = {}
    if os.path.exists(path):
        with open(path, newline="", encoding="utf-8") as f:
            for r in csv.DictReader(f):
                last[tuple(r[k] for k in key)] = r["value"]
    new = [(k, v) for k, v in sorted(now.items()) if last.get(k) != v]
    if gone is not None:
        new += [(k, gone) for k, v in sorted(last.items()) if k not in now and v != gone]
    if not new:
        return 0
    first = not os.path.exists(path)
    os.makedirs(FOLDER, exist_ok=True)
    with open(path, "a", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        if first:
            w.writerow(columns)
        w.writerows([common.COLLECTED_AT[:10], *k, v] for k, v in new)
    return len(new)


def log(stock_themes):
    with open(os.path.join(common.ROOT, "funds.csv"), encoding="utf-8") as f:
        funds = {(r["ticker"], field): (r.get(field) or "").strip()
                 for r in csv.DictReader(f) for field in ("company", "name", "bucket", "style", "theme")}
    a = _log("funds.csv", ["date", "fund", "field", "value"], ("fund", "field"), funds, gone="(removed)")
    b = _log("stock_themes.csv", ["date", "id", "value"], ("id",), {(k,): v for k, v in stock_themes.items()})
    print(f"labels: {a} fund and {b} stock label changes noted")
