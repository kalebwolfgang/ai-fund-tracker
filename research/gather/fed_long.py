"""The Fed's rate (what banks really paid each other overnight, and the Fed's target) by day from 2009, for the 17-year tests. Source: New York Fed, open data. Saves data/long/fed_rate.csv"""
import datetime as dt
import os
import pandas as pd
import requests
r = requests.get("https://markets.newyorkfed.org/api/rates/unsecured/effr/search.json", params={"startDate": "2009-01-01", "endDate": dt.date.today().isoformat()}, timeout=60)
r.raise_for_status()
d = pd.DataFrame(r.json()["refRates"])
d = d.rename(columns={"effectiveDate": "day", "percentRate": "rate", "targetRateFrom": "low", "targetRateTo": "high"})[["day", "rate", "low", "high"]].sort_values("day")
d.to_csv(os.path.join("data", "long", "fed_rate.csv"), index=False)
print(len(d), d.head(2).to_string(), d.tail(2).to_string())
