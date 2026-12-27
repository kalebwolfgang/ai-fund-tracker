"""Madison: one CSV with every Madison ETF; we keep our own.

https://madisonfunds.com/data/etf/MadisonAdvWeb.40M3.M3_ETF_Holdings.csv

The file name never changes; it is overwritten each night, so each run saves a dated copy.
Same "Filepoint" format and next-day date rule as Roundhill and Amplify (filepoint.py):
the file dated 12/28/2026 carries Dec 24 closing prices (33 of 33 stocks that other
companies' Dec 24 files hold match; checked Dec 26, 2026).
"""

from collector import common
from collector.readers import filepoint

COMPANY = "Madison"
URL = "https://madisonfunds.com/data/etf/MadisonAdvWeb.40M3.M3_ETF_Holdings.csv"


def run():
    r = common.get(URL)
    if r.status_code != 200 or not r.text.lstrip("\ufeff").startswith("Date,Account"):
        raise RuntimeError(f"Madison file not available (HTTP {r.status_code})")
    return filepoint.collect(COMPANY, URL, r.text, set(common.funds_for(COMPANY)))
