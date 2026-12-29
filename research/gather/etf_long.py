"""SPY and a few plain ETFs since 2009 with dividends, to measure the 17-year tests against. By hand: Actions > Research data > script: etf_long. Same source as the tracker's own prices.
SAVES data/long/etfs.csv: day, etf, close, dividend. With args "industries": the big industry ETFs instead, SAVES data/long/industry_etfs.csv.xz"""
import datetime as dt
import os, sys, time
from zoneinfo import ZoneInfo
import pandas as pd
import requests
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..")
sys.path.insert(0, ROOT)
from collector import prices
IND = sys.argv[1:] == ["industries"]
LIST = "XLK XLF XLV XLE XLI XLP XLY XLU XLB XLRE XLC VNQ VOX IYR KBE KRE KIE KCE IBB XBI XPH IHI IHF XRT ITA ITB XHB XOP OIH XME IYT SOXX SMH IGV FDN PBJ" if IND else "SPY QQQ IWM IWB MDY RSP IWD IWF MTUM QUAL USMV VLUE"
rows = []
for s in LIST.split():
    # asked by dates: "max" gives only one price a month
    r = requests.get(f"https://query1.finance.yahoo.com/v8/finance/chart/{s}?period1=1243814400&period2={int(time.time())}&interval=1d&events=div", headers=prices.HEADERS, timeout=30)
    r.raise_for_status()
    x = r.json()["chart"]["result"][0]
    day = lambda t: dt.datetime.fromtimestamp(t, ZoneInfo("America/New_York")).date().isoformat()
    got = [{"date": day(t), "close": c} for t, c in zip(x["timestamp"], x["indicators"]["quote"][0]["close"]) if c]
    div = {day(v["date"]): v["amount"] for v in x.get("events", {}).get("dividends", {}).values()}
    rows += [(r["date"], s, r["close"], div.get(r["date"], "")) for r in got if r["date"] >= "2009-06-01"]
    print(s, len(got), got[0]["date"], got[-1]["date"], len(div))
    time.sleep(2)
os.makedirs(os.path.join(ROOT, "data", "long"), exist_ok=True)
pd.DataFrame(rows, columns=["day", "etf", "close", "dividend"]).to_csv(os.path.join(ROOT, "data", "long", "industry_etfs.csv.xz" if IND else "etfs.csv"), index=False, lineterminator="\n")
