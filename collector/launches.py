"""New theme ETFs listing, and theme ETFs closing.

Run with:  python -m collector.launches   (part of the daily workflow; checks once a day)

Reads the Nasdaq symbol directory (every US-listed security, ETFs marked),
keeps the ETFs whose names match a theme, and compares with the last check:
  data/status/etf_directory.csv   every theme ETF seen so far
  data/status/launches.csv        one row per listing or closing, with the day it was first noticed
The first run only records what exists; listings and closings count from then on.
Plain download and word matching, no AI.
"""

import csv
import os
import re
from datetime import date

import requests

from collector import archive, common

URL = "https://www.nasdaqtrader.com/dynamic/SymDir/nasdaqtraded.txt"
DIR_FILE = os.path.join(common.DATA, "status", "etf_directory.csv")
EVENTS = os.path.join(common.DATA, "status", "launches.csv")

# Checked in this order; the first match names the theme.
THEMES = [
    ("Leveraged and single-stock", r"\b[23]X\b|\b1\.5X\b|LEVERAGED|DAILY TARGET|INVERSE|\bBULL\b|\bBEAR\b|ULTRA ?PRO|\bLONG [A-Z]{2,5} DAILY"),
    ("Crypto", r"BITCOIN|ETHER(EUM)?\b|CRYPTO|BLOCKCHAIN|SOLANA|\bXRP\b|DIGITAL ASSET"),
    ("Quantum", r"QUANTUM"),
    ("Space", r"\bSPACE\b|ORBIT|SATELLIT"),
    ("Defense", r"DEFEN[CS]E|AEROSPACE|MILITARY"),
    ("Robotics and physical AI", r"ROBOT|HUMANOID|AUTOMATION|PHYSICAL AI|DRONE|ACTUATOR"),
    ("Semiconductors and memory", r"SEMICONDUCTOR|\bCHIPS?\b|MEMORY"),
    ("Components and optics", r"PHOTONIC|OPTIC|MLCC|ELECTRONIC COMPONENT"),
    ("Cloud and data centers", r"CLOUD|DATA ?CENT|DIGITAL INFRASTRUCTURE"),
    ("Cybersecurity", r"CYBER|FUTURE SECURITY"),
    ("Autonomous vehicles and EVs", r"AUTONOMOUS|ELECTRIC VEHICLE|ROBOTAXI|SELF-DRIVING|MOBILITY|\bEV\b"),
    ("Power, nuclear and infrastructure", r"NUCLEAR|URANIUM|REACTOR|ELECTRIFICATION|POWER INFRA|\bGRID\b|CLEAN ENERGY|ENERGY TRANSITION|\bPOWER\b"),
    ("Connectivity", r"\b5G\b|NEXTG|INTERNET OF THINGS|CONNECTIVITY"),
    ("Health and biotech", r"GENOMIC|BIOTECH|BIOREVOLUTION"),
    ("AI and software", r"ARTIFICIAL INTELLIGENCE|\bAI\b|\bA\.I\.|GENERATIVE|MACHINE LEARNING|\bLLM\b|INTELLIGENT MACHINES|SOFTWARE"),
]
SKIP = re.compile(r"COVERED CALL|OPTION INCOME|PREMIUM INCOME|BUFFER|\bYIELD\b|\bINCOME\b", re.I)


def theme_of(name):
    n = name.upper()
    if SKIP.search(n):
        return ""
    for theme, pat in THEMES:
        if re.search(pat, n):
            return theme
    return ""


def issuer_of(name):
    """A rough issuer label: the name's first two words (\"Global X\", \"iShares A.I.\" -> \"iShares\")."""
    words = name.split()
    if not words:
        return ""
    if words[0].lower() in ("ishares", "spdr", "invesco", "vaneck", "roundhill", "wisdomtree", "kraneshares",
                            "amplify", "fidelity", "defiance", "direxion", "proshares", "tema", "ark"):
        return words[0]
    return " ".join(words[:2])


CHANGES = os.path.join(common.DATA, "status", "symbol_changes.csv")


def all_securities(text):
    """{symbol: (name, is_etf)} for every security in the directory file."""
    lines = text.splitlines()
    head = lines[0].split("|")
    out = {}
    for line in lines[1:]:
        parts = line.split("|")
        if len(parts) != len(head):
            continue
        row = dict(zip(head, parts))
        if row.get("Test Issue") == "Y":
            continue
        out[row["Symbol"].strip().upper()] = (row["Security Name"].strip(), row.get("ETF") == "Y")
    return out


def snapshot(text, today):
    """The directory is overwritten every day, so keep a dated copy (a full one each month,
    then each day's changes: see collector/archive.py), and log ticker and name changes against the previous copy. A ticker change
    otherwise looks like a fund selling one stock and buying another."""
    today = common.market_day(date.fromisoformat(today)).isoformat()     # filed like everything in data/raw
    folder = archive.nasdaq_folder()
    if archive.newest_file(today):
        return "snapshot already saved today"
    prev_days = sorted(d for d in os.listdir(folder) if d < today and archive.newest_file(d)) if os.path.isdir(folder) else []
    before = archive.newest_file(prev_days[-1]) if prev_days else None
    try:
        earlier = archive.read_nasdaq(before) if before else None
    except Exception as e:
        print(f"::warning::the last Nasdaq list can't be read ({e}); saving a full copy")
        before = earlier = None
    common.save_raw("Nasdaq", date.fromisoformat(today), *archive.pack_nasdaq(today, text, before))
    if earlier is None:
        return "first snapshot saved"
    old = all_securities(earlier)
    new = all_securities(text)
    changes = []
    gone = {s: v for s, v in old.items() if s not in new}
    came = {s: v for s, v in new.items() if s not in old}
    by_name = {v[0]: s for s, v in came.items()}
    for sym, (name, etf) in gone.items():
        if name in by_name:
            changes.append({"date": today, "kind": "ticker change", "old": sym, "new": by_name[name], "name": name, "etf": etf})
    for sym in old.keys() & new.keys():
        if old[sym][0] != new[sym][0]:
            changes.append({"date": today, "kind": "name change", "old": old[sym][0], "new": new[sym][0], "name": sym, "etf": new[sym][1]})
    if changes:
        first = not os.path.exists(CHANGES)
        with open(CHANGES, "a", newline="", encoding="utf-8") as f:
            w = csv.DictWriter(f, fieldnames=["date", "kind", "old", "new", "name", "etf"])
            if first:
                w.writeheader()
            w.writerows(changes)
    return f"snapshot saved; {len(changes)} ticker or name changes"


def fetch():
    r = requests.get(URL, headers=common.HEADERS, timeout=60)
    r.raise_for_status()
    print("nasdaq directory:", snapshot(r.text, common.today_eastern().isoformat()))
    lines = r.text.splitlines()
    head = lines[0].split("|")
    out = {}
    for line in lines[1:]:
        parts = line.split("|")
        if len(parts) != len(head):
            continue
        row = dict(zip(head, parts))
        if row.get("ETF") != "Y" or row.get("Test Issue") == "Y":
            continue
        name = row["Security Name"].strip()
        th = theme_of(name)
        if th:
            out[row["Symbol"].strip().upper()] = (name, th)
    return out


def read_directory():
    if not os.path.exists(DIR_FILE):
        return None, {}
    with open(DIR_FILE, encoding="utf-8") as f:
        first = f.readline()
        checked = first.strip().split("checked ")[-1] if first.startswith("#") else None
        rows = {r["symbol"]: r for r in csv.DictReader(f)}
    return checked, rows


def main():
    today = common.today_eastern().isoformat()
    checked, known = read_directory()
    now = fetch()
    if checked == today:
        print("launches: already checked today")
        return
    if known and len(now) < 0.8 * len(known):
        print(f"launches: directory looks incomplete ({len(now)} theme ETFs, had {len(known)}); skipped")
        return
    events = []
    if known:
        for sym in sorted(now.keys() - known.keys()):
            name, th = now[sym]
            events.append({"date": today, "symbol": sym, "name": name, "theme": th, "issuer": issuer_of(name), "event": "listed"})
        for sym in sorted(known.keys() - now.keys()):
            r = known[sym]
            events.append({"date": today, "symbol": sym, "name": r["name"], "theme": r["theme"], "issuer": r["issuer"], "event": "closed"})
    rows = []
    for sym, (name, th) in sorted(now.items()):
        old = known.get(sym)
        rows.append({"symbol": sym, "name": name, "theme": th, "issuer": issuer_of(name),
                     "first_seen": old["first_seen"] if old else (today if known else "")})
    os.makedirs(os.path.dirname(DIR_FILE), exist_ok=True)
    with open(DIR_FILE, "w", newline="", encoding="utf-8") as f:
        f.write(f"# Theme ETFs in the Nasdaq symbol directory, checked {today}\n")
        w = csv.DictWriter(f, fieldnames=["symbol", "name", "theme", "issuer", "first_seen"])
        w.writeheader()
        w.writerows(rows)
    if events:
        new_file = not os.path.exists(EVENTS)
        with open(EVENTS, "a", newline="", encoding="utf-8") as f:
            w = csv.DictWriter(f, fieldnames=["date", "symbol", "name", "theme", "issuer", "event"])
            if new_file:
                w.writeheader()
            w.writerows(events)
    print(f"launches: {len(rows)} theme ETFs, {sum(e['event'] == 'listed' for e in events)} new, "
          f"{sum(e['event'] == 'closed' for e in events)} closed" + ("" if known else " (first check: nothing counted yet)"))


if __name__ == "__main__":
    main()
