"""The Fed's rate every day since 2017, from the New York Fed's own free data service (no key needed). By hand: Actions > Research data > script: fed_rate.
SAVES data/outside/fed_rate.csv: day, rate (what banks really paid that day), low and high (the Fed's target). A day's rate is published the next morning."""
import datetime as dt
import os

import pandas as pd
import requests

r = requests.get("https://markets.newyorkfed.org/api/rates/unsecured/effr/search.json", params={"startDate": "2017-01-01", "endDate": dt.date.today().isoformat()}, timeout=60)
r.raise_for_status()
x = pd.DataFrame(r.json()["refRates"])[["effectiveDate", "percentRate", "targetRateFrom", "targetRateTo"]].set_axis(["day", "rate", "low", "high"], axis=1).sort_values("day")
x.to_csv(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "data", "outside", "fed_rate.csv"), index=False)
c = x[x.high != x.high.shift()]
print(len(x), x.day.min(), x.day.max()); print(c.to_string())
