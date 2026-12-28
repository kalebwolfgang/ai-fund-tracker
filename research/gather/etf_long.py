"""SPY and a few plain ETFs since 2009 with dividends, to measure the 17-year tests against. By hand: Actions > Research data > script: etf_long. Same source as the tracker's own prices.
SAVES data/long/etfs.csv: day, etf, close, dividend"""
import os, sys, time
import pandas as pd
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..")
sys.path.insert(0, ROOT)
from collector import market
rows = []
for s in "SPY QQQ IWM IWB MDY RSP IWD IWF MTUM QUAL USMV VLUE".split():
    got, events, cur = market.fetch(s, "max")
    div = {d: v for d, kind, v in events if kind == "dividend"}
    rows += [(r["date"], s, r["close"], div.get(r["date"], "")) for r in got if r["date"] >= "2009-06-01"]
    print(s, len(got), got[0]["date"], got[-1]["date"], len(div))
    time.sleep(2)
os.makedirs(os.path.join(ROOT, "data", "long"), exist_ok=True)
pd.DataFrame(rows, columns=["day", "etf", "close", "dividend"]).to_csv(os.path.join(ROOT, "data", "long", "etfs.csv"), index=False, lineterminator="\n")
