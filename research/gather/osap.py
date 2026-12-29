"""212 known stock signals since the 1920s to 1960s: the monthly return of the best and worst tenth of US stocks by each (Dec 28, 2026).      GitHub > Actions > Research data > osap
Source: Open Source Asset Pricing, Chen & Zimmermann (2022), "Open Source Cross-Sectional Asset Pricing", Critical Finance Review 11(2), 207-264. Release 2026.10, licence CC BY 4.0. https://huggingface.co/datasets/OpenSourceAP/CrossSection
Every tenth is weighted by company size (so big companies count most, closest to what we can buy). Port 10 = the end the original paper expects to win.
SAVES data/long/osap_vw.csv.xz (month, one column per signal and tenth: 10, 09 and 01; returns in percent), osap_doc.csv (what each signal is), sp500_month.csv (S&P 500 with dividends by month: price from Yahoo, dividends from Shiller's table)"""
import io
import os
import sys
import time

import pandas as pd
import requests

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."); sys.path.insert(0, ROOT); OUT = os.path.join(ROOT, "data", "long", "")
from collector import prices
from huggingface_hub import hf_hub_download
get = lambda f: hf_hub_download("OpenSourceAP/CrossSection", f, repo_type="dataset", revision="Data-Release-2026.10")
d = pd.read_csv(get("SignalDoc.csv")); print(d.columns.tolist()); d.to_csv(OUT + "osap_doc.csv", index=False)
x = pd.read_parquet(get("Portfolios/Full Sets Alt/PredictorAltPorts_DecilesVW.parquet")); print(x.head(), x.port.unique(), x.date.min(), x.date.max(), x.signalname.nunique())
x["month"] = pd.to_datetime(x.date).dt.strftime("%Y-%m"); y = x[x.port.isin(["10", "09", "01"])]; y = y.assign(c=y.signalname + "|" + y.port).pivot_table(index="month", columns="c", values="ret").round(3); print(y.shape); y.to_csv(OUT + "osap_vw.csv.xz")
r = requests.get(f"https://query1.finance.yahoo.com/v8/finance/chart/%5EGSPC?period1=-1325583000&period2={int(time.time())}&interval=1d", headers=prices.HEADERS, timeout=60).json()["chart"]["result"][0]
p = pd.Series(r["indicators"]["quote"][0]["close"], index=pd.to_datetime(r["timestamp"], unit="s")).dropna(); m = p.groupby(p.index.strftime("%Y-%m")).last()
s = pd.read_csv(io.StringIO(requests.get("https://raw.githubusercontent.com/datasets/s-and-p-500/main/data/data.csv", timeout=60).text)); s["month"] = s.Date.str[:7]; div = s.set_index("month").Dividend.replace(0, None).astype(float) / 12
z = pd.DataFrame({"price": m}); z["dividend"] = div.reindex(z.index).ffill(); z["ret"] = ((z.price + z.dividend) / z.price.shift(1) - 1) * 100; z.index.name = "month"; z.round(4).to_csv(OUT + "sp500_month.csv"); print(z.iloc[[1, 400, -2]])
