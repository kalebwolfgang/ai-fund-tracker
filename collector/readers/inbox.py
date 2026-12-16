"""Inbox: data collected in a real browser for companies that block scripts.

WisdomTree, Global X, Invesco and Neuberger Berman turn away requests from
GitHub's servers. A Claude browser routine (see BROWSER_ROUTINE.md) opens
their pages in Kaleb's Chrome, reads the data inside the page with the
scripts in routine/, and saves one text file per fund here:

    data/inbox/{company}/{FUND}.txt

File format (one value per line, fields split by "|"):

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

import importlib
import os

from collector import common

INBOX = os.path.join(common.DATA, "inbox")
MODULES = {
    "WisdomTree": "wisdomtree",
    "Global X": "globalx",
    "Invesco": "invesco",
    "Neuberger Berman": "neuberger",
}


def parse_file(path):
    meta = {}
    rows = []
    with open(path, encoding="utf-8") as f:
        for line in f.read().splitlines():
            if not line.strip():
                continue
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


def run():
    report = {"source": "data/inbox (browser routine)", "funds": {}}
    stats = []
    if not os.path.isdir(INBOX):
        report["funds"]["(none)"] = "inbox is empty"
        return report

    for company_dir in sorted(os.listdir(INBOX)):
        folder = os.path.join(INBOX, company_dir)
        if not os.path.isdir(folder):
            continue
        for name in sorted(os.listdir(folder)):
            if not name.endswith(".txt"):
                continue
            path = os.path.join(folder, name)
            key = f"{company_dir}/{name}"
            try:
                company, fund, label, facts, holdings = parse_file(path)
                module = importlib.import_module(f"collector.readers.{MODULES[company]}")
                as_of, rows, stat, so_note = module.from_inbox(fund, label, facts, holdings)
                with open(path, encoding="utf-8") as f:
                    common.save_raw(company, as_of, f"{fund}_inbox.txt", f.read())
                saved = common.save_holdings(fund, as_of, rows)
                if stat:
                    stats.append(stat)
                types = {}
                for x in rows:
                    types[x["line_type"]] = types.get(x["line_type"], 0) + 1
                weights = sum(x["weight_pct"] or 0 for x in rows)
                report["funds"][fund] = (
                    f"{company}: {'saved' if saved else 'already had'} {len(rows)} lines for {as_of} {types}, "
                    f"weights {weights:.2f}%; {so_note}"
                )
                os.remove(path)
            except Exception as e:
                report["funds"][key] = f"FAILED: {type(e).__name__}: {e}"

    report["stats_rows_added"] = common.save_stats(stats)
    problems = [f for f, v in report["funds"].items() if "FAILED" in v or "NOT found" in v]
    if problems:
        report["problems"] = problems
    return report
