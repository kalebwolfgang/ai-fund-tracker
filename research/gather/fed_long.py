"""The Fed's rate (what banks really paid each other overnight, and the Fed's target) by day from July 2000 (as far back as the New York Fed gives it), and five big funds from 1999 with dividends (Yahoo). Source: New York Fed, open data. Saves data/long/fed_rate.csv and funds_1999.csv"""
import datetime as dt
import os
import pandas as pd
import requests
r = requests.get("https://markets.newyorkfed.org/api/rates/unsecured/effr/search.json", params={"startDate": "2000-07-03", "endDate": dt.date.today().isoformat()}, timeout=60)
r.raise_for_status()
d = pd.DataFrame(r.json()["refRates"])
d = d.rename(columns={"effectiveDate": "day", "percentRate": "rate", "targetRateFrom": "low", "targetRateTo": "high"})[["day", "rate", "low", "high"]].sort_values("day")
d.to_csv(os.path.join("data", "long", "fed_rate.csv"), index=False)
print(len(d), d.head(2).to_string(), d.tail(2).to_string())

import sys, time
from zoneinfo import ZoneInfo
sys.path.insert(0, ".")
from collector import prices
out = []
for s in ("SPY", "QQQ", "IWM", "XLU", "XLK"):
    r = requests.get(f"https://query1.finance.yahoo.com/v8/finance/chart/{s}?period1=915148800&period2={int(time.time())}&interval=1d&events=div", headers=prices.HEADERS, timeout=30)
    r.raise_for_status()
    x = r.json()["chart"]["result"][0]
    day = lambda t: dt.datetime.fromtimestamp(t, ZoneInfo("America/New_York")).date().isoformat()
    div = {day(v["date"]): v["amount"] for v in x.get("events", {}).get("dividends", {}).values()}
    out += [(day(t), s, round(c, 4), div.get(day(t))) for t, c in zip(x["timestamp"], x["indicators"]["quote"][0]["close"]) if c]
    time.sleep(1)
pd.DataFrame(out, columns=["day", "etf", "close", "dividend"]).to_csv(os.path.join("data", "long", "funds_1999.csv"), index=False)
print(len(out))
