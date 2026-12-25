"""Reads back the two archives that are saved in a compact form. Plain Python, no AI.

    from collector import archive
    archive.pages("2026-12-28")       every fund page saved that day: [{at, url, text}]
    archive.nasdaq("2026-12-28")      the whole Nasdaq symbol directory of that day, exactly as posted

Fund pages: data/pages/{day}_{time}.jsonl.xz, one file per run (until Dec 24, 2026: {day}.jsonl.gz).
Nasdaq: a full copy on the first day of each month (nasdaqtraded.txt.gz), and on the other days only
what changed since the day before (nasdaqtraded_changes.json.gz), with the SHA-256 fingerprint of the
full list, so a rebuilt copy is always checked.
"""
import difflib
import glob
import gzip
import hashlib
import json
import lzma
import os

from collector import common

FULL, CHANGES = "nasdaqtraded.txt.gz", "nasdaqtraded_changes.json.gz"


def pages(day):
    out = []
    for p in sorted(glob.glob(os.path.join(common.DATA, "pages", day + "*.jsonl.*"))):
        with (gzip.open if p.endswith(".gz") else lzma.open)(p, "rt", encoding="utf-8", newline="\n") as f:
            out += [json.loads(line) for line in f]
    return out


def _sha(text):
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def nasdaq_folder():
    return os.path.join(common.DATA, "raw", "Nasdaq")


def newest_file(day):
    """The last copy saved for a day, as '{day}/{file}', or None."""
    folder = os.path.join(nasdaq_folder(), day)
    names = os.listdir(folder) if os.path.isdir(folder) else []
    if CHANGES in names:
        return f"{day}/{CHANGES}"
    full = sorted((n for n in names if n.startswith("nasdaqtraded.txt")), key=lambda n: (len(n), n))
    return f"{day}/{full[-1]}" if full else None


def read_nasdaq(name):
    """The full list behind one saved file, rebuilt from the last full copy if needed."""
    steps = []
    while name.endswith(CHANGES):
        with gzip.open(os.path.join(nasdaq_folder(), name), "rt", encoding="utf-8") as f:
            steps.append(json.load(f))
        name = steps[-1]["from"]
    with gzip.open(os.path.join(nasdaq_folder(), name), "rb") as f:
        text = f.read().decode("utf-8")
    for step in reversed(steps):
        text = apply(text, step["changes"])
        if _sha(text) != step["sha256"]:
            raise ValueError(f"the Nasdaq list rebuilt from {name} doesn't match its fingerprint")
    return text


def nasdaq(day):
    name = newest_file(day)
    return read_nasdaq(name) if name else None


def differences(old, new):
    """[[first line, last line, [the lines that replace them]]] to turn the old text into the new one."""
    a, b = old.split("\n"), new.split("\n")
    ops = difflib.SequenceMatcher(None, a, b, autojunk=False).get_opcodes()
    return [[i1, i2, b[j1:j2]] for tag, i1, i2, j1, j2 in ops if tag != "equal"]


def apply(old, changes):
    lines = old.split("\n")
    for i1, i2, new in reversed(changes):
        lines[i1:i2] = new
    return "\n".join(lines)


def pack_nasdaq(day, text, before):
    """(file name, content) to save for `day`. `before` is the newest earlier file, or None."""
    if before and before[:7] == day[:7]:
        step = {"day": day, "from": before, "sha256": _sha(text), "changes": differences(read_nasdaq(before), text)}
        if _sha(apply(read_nasdaq(before), step["changes"])) == step["sha256"]:
            return CHANGES, gzip.compress(json.dumps(step, ensure_ascii=False).encode("utf-8"), mtime=0)
    return FULL, gzip.compress(text.encode("utf-8"), mtime=0)
