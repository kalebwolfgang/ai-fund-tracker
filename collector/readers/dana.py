"""Dana: one CSV for its one ETF, DIVE.

https://danaetfs.com/wp-content/uploads/data/TidalFG_Holdings_DIVE.csv

The file name never changes; it is overwritten each night, so each run saves a dated copy.
Same "Filepoint" format and next-day date rule as Roundhill and Amplify (filepoint.py):
the file dated 12/28/2026 carries Dec 24 closing prices (28 of 28 stocks that other
companies' Dec 24 files hold match; checked Dec 27, 2026).
"""

from collector import common
from collector.readers import filepoint

COMPANY = "Dana"
URL = "https://danaetfs.com/wp-content/uploads/data/TidalFG_Holdings_DIVE.csv"


def run():
    r = common.get(URL)
    if r.status_code != 200 or not r.text.lstrip("\ufeff").startswith("Date,Account"):
        raise RuntimeError(f"Dana file not available (HTTP {r.status_code})")
    return filepoint.collect(COMPANY, URL, r.text, set(common.funds_for(COMPANY)))
