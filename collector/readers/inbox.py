"""Inbox: data collected in a real browser for companies that block scripts.

WisdomTree, Global X, Invesco and Neuberger Berman turn away requests from
GitHub's servers. A Claude browser routine (see BROWSER_ROUTINE.md) opens
their pages in Kaleb's Chrome, reads the data inside the page with the
scripts in routine/, and saves one text file per company per day, which is
uploaded here:

    data/inbox/{Company}-{YYYY-MM-DD}.txt     (any subfolder of data/inbox works)

A file holds one block per fund, split by blank lines. Block format (fields
split by "|"):

    #company WisdomTree
    #fund WTAI
    #label 2026-12-15
    #facts key=value|key=value|...
    #cols name1|name2|...
    #count 52
    value1|value2|...        (one line per holding, #count lines)

This reader checks each file (line count, columns), hands the lines to that
company's own reader (from_inbox), saves the result in the standard format,
keeps the inbox file in data/raw/ and removes it from the inbox. Nothing is
downloaded here: the files are already in the repo.
"""

import datetime as dt
import importlib
import os

from collector import common, daycheck

INBOX = os.path.join(common.DATA, "inbox")
MODULES = {
    "WisdomTree": "wisdomtree",
    "Global X": "globalx",
    "Invesco": "invesco",
    "Neuberger Berman": "neuberger",
}


def split_blocks(text):
    """One file can hold several funds: each block starts at a #company line."""
    blocks, current = [], []
    for line in text.splitlines():
        if line.startswith("#company") and current:
            blocks.append(current)
            current = []
        if line.strip():
            current.append(line)
    if current:
        blocks.append(current)
    return blocks


def parse_block(lines):
    meta = {}
    rows = []
    for line in lines:
        if line.startswith("#"):
            key, _, value = line[1:].partition(" ")
            meta[key.strip()] = value.strip()
        else:
            rows.append(line.split("|"))
    for key in ("company", "fund", "label", "cols", "count"):
        if key not in meta:
            raise RuntimeError(f"missing #{key} line")
    cols = meta["cols"].split("|")
    if len(rows) != int(meta["count"]):
        raise RuntimeError(f"expected {meta['count']} holding lines, found {len(rows)}")
    bad = [i for i, r in enumerate(rows, 1) if len(r) != len(cols)]
    if bad:
        raise RuntimeError(f"lines with the wrong number of fields: {bad[:5]}")
    facts = {}
    if meta.get("facts"):
        for part in meta["facts"].split("|"):
            k, _, v = part.partition("=")
            facts[k.strip()] = v.strip()
    holdings = [dict(zip(cols, r)) for r in rows]
    return meta["company"], meta["fund"], meta["label"], facts, holdings


def inbox_files():
    found = []
    for root, _dirs, names in os.walk(INBOX):
        for name in names:
            if name.lower().endswith(".txt"):
                found.append(os.path.join(root, name))
    return sorted(found)


def check_days(blocks):
    """{(company, label): the trading day those holdings really are}. The company's own date
    is only a claim: it can't be a day that isn't over, and the stock prices in the lines
    have to match that day in other companies' files (see collector/daycheck.py)."""
    groups = {}
    for lines in blocks:
        try:
            company, fund, label, facts, holdings = parse_block(lines)
            if fund in common.BENCHMARKS:
                continue
            module = importlib.import_module(f"collector.readers.{MODULES[company]}")
            as_of, rows, _, _ = module.from_inbox(fund, label, facts, holdings)
            groups.setdefault((company, label, common.settled_day(as_of)), []).extend(rows)
        except Exception:
            continue                 # run() reports a block that can't be read
    return {(c, label): daycheck.real_day(c, day, rows) for (c, label, day), rows in groups.items()}


def run():
    report = {"source": "data/inbox (browser routine)", "funds": {}}
    stats = []
    files = inbox_files() if os.path.isdir(INBOX) else []
    if not files:
        report["funds"]["(none)"] = "inbox is empty"
        return report

    for path in files:
        name = os.path.relpath(path, INBOX)
        with open(path, encoding="utf-8-sig") as f:
            text = f.read()
        blocks = split_blocks(text)
        failed = 0
        days = check_days(blocks)
        if not blocks:
            report["funds"][name] = "FAILED: file is empty"
            continue
        for i, lines in enumerate(blocks, 1):
            key = f"{name} block {i}"
            try:
                company, fund, label, facts, holdings = parse_block(lines)
                key = f"{name} {fund}"
                if fund in common.BENCHMARKS:
                    # A benchmark (QQQ): only its price for the day, no holdings.
                    # Invesco's "effectiveDate" moves to the new day before the new price is
                    # posted, so the price is dated like the Invesco holdings in the same file
                    # (the last close they describe). A price equal to the last one saved is
                    # yesterday's price again and is skipped.
                    nav = float(facts["nav"])
                    effective = common.settled_day(dt.date.fromisoformat(facts["effectiveDate"][:10]))
                    day = max([d for (c, _), d in days.items() if c == company], default=effective).isoformat()
                    last = common.last_benchmark(fund)
                    if last and abs(last[1] - nav) < 0.0001:      # saved with 4 decimals
                        report["funds"][fund] = f"benchmark: NAV {nav} unchanged since {last[0]}; not saved again"
                        continue
                    if last and day <= last[0]:
                        # A new price, but the holdings in this file are not newer yet:
                        # it is the next trading day's close (never later than effectiveDate).
                        from collector.health import trading_days
                        nxt = [d for d in trading_days(last[0], effective.isoformat()) if d > last[0]]
                        if not nxt:
                            report["funds"][fund] = f"benchmark: NAV {nav} has no new trading day to go with; not saved"
                            continue
                        day = nxt[0]
                    added = common.save_benchmark(fund, {day: nav})
                    report["funds"][fund] = f"benchmark: NAV {nav} for {day} ({added} new)"
                    continue
                module = importlib.import_module(f"collector.readers.{MODULES[company]}")
                as_of, rows, stat, so_note = module.from_inbox(fund, label, facts, holdings)
                claimed, as_of = as_of, days.get((company, label), common.settled_day(as_of))
                for x in rows:
                    x["as_of"] = as_of.isoformat()
                moved = "" if label[:10] == as_of.isoformat() or claimed == as_of else f" (the site said {label})"
                common.save_raw(company, as_of, f"{fund}_inbox.txt", "\n".join(lines) + "\n")
                saved = common.save_holdings(fund, as_of, rows)
                if stat:
                    if as_of < claimed and stat["as_of"] == claimed.isoformat():
                        stat["as_of"] = as_of.isoformat()      # the price came with the mislabeled holdings
                    stats.append(stat)
                types = {}
                for x in rows:
                    types[x["line_type"]] = types.get(x["line_type"], 0) + 1
                weights = sum(x["weight_pct"] or 0 for x in rows)
                report["funds"][fund] = (
                    f"{company}: {'saved' if saved else 'already had'} {len(rows)} lines for {as_of}{moved} {types}, "
                    f"weights {weights:.2f}%; {so_note}"
                )
            except Exception as e:
                failed += 1
                report["funds"][key] = f"FAILED: {type(e).__name__}: {e}"
        if failed:
            # Keep the file so it can be checked; the good funds are already saved.
            continue
        os.remove(path)

    report["stats_rows_added"] = common.save_stats(stats)
    problems = [f for f, v in report["funds"].items() if "FAILED" in v or "NOT found" in v]
    if problems:
        report["problems"] = problems
    return report
