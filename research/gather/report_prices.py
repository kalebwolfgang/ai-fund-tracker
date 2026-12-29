"""Daily prices of the 50 largest companies and SPY since 2000, to put a % return next to every quarterly report.
Same source as the project's daily prices (Yahoo's chart page). SAVES data/long/reports/prices.csv.xz: day, ticker, open, close, whole (close with dividends and splits taken into account)."""
import datetime, os, sys, time
import pandas as pd
import requests

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."); OUT = os.path.join(ROOT, "data", "long", "reports", "")
if __name__ == "__main__":
    L = pd.read_csv(os.path.join(ROOT, "data", "labels", "largest50.csv"), dtype=str).ticker.tolist() + ["SPY"]; rows = []
    TECH = "tech" in sys.argv[1:]          # python report_prices.py tech: the tech companies of tech.csv that still trade -> prices_tech.csv.xz
    if TECH: x = pd.read_csv(os.path.join(ROOT, "data", "labels", "tech.csv"), dtype=str); L = [t for t in x.ticker[x.still_here == "True"] if t not in L and "_" not in t]
    MORE = "more" in sys.argv[1:]          # python report_prices.py more TEL XRX: companies the SEC files lose when their share number changed, though they still trade -> prices_more.csv.xz
    if MORE: L = [t for t in sys.argv[1:] if t != "more"]
    for t in L:
        s = {"BRK": "BRK-B", "SQ": "XYZ", "JDSU": "VIAV"}.get(t, t); start = int(datetime.datetime(1999, 12, 1).timestamp())
        for n in range(4):
            r = requests.get(f"https://query1.finance.yahoo.com/v8/finance/chart/{s}?period1={start}&period2={int(time.time())}&interval=1d&events=div%2Csplit", headers={"User-Agent": "Mozilla/5.0 (ai-fund-tracker research)"}, timeout=60)
            if r.ok: break
            time.sleep(20)
        if not r.ok: print(t, r.status_code); continue
        c = (r.json()["chart"]["result"] or [{}])[0]
        if "timestamp" not in c: print(t, "no prices"); continue
        q = c["indicators"]["quote"][0]; d = pd.DataFrame({"day": pd.to_datetime(c["timestamp"], unit="s").tz_localize("UTC").tz_convert("America/New_York").strftime("%Y-%m-%d"), "ticker": t, "open": q["open"], "close": q["close"], "whole": c["indicators"]["adjclose"][0]["adjclose"]}).dropna()
        d = d.drop_duplicates("day", keep="last").dropna(subset=["whole"])
        if len(d) < 100: print(t, "too few prices", len(d)); continue
        rows.append(d); print(t, len(d), d.day.iloc[0], d.day.iloc[-1], round(d.close.iloc[-1], 2), "biggest day", round((d.whole.pct_change().abs().max()) * 100), "%", flush=True); time.sleep(1)
    p = pd.concat(rows); p[["open", "close", "whole"]] = p[["open", "close", "whole"]].astype(float).map(lambda x: float(f"{x:.6g}")); p.to_csv(OUT + ("prices_more.csv.xz" if MORE else "prices_tech.csv.xz" if TECH else "prices.csv.xz"), index=False); print(len(p))
