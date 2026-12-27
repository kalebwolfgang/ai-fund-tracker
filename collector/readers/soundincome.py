"""Sound Income: one CSV for its stock ETF, DIVY.

https://www.soundetfs.com/wp-content/uploads/data/TidalFG_Holdings_DIVY.csv

The file name never changes; it is overwritten each night, so each run saves a dated copy.
Same "Filepoint" format and next-day date rule as Roundhill and Amplify (filepoint.py):
the file dated 12/28/2026 carries Dec 24 closing prices (21 of 22 stocks that other
companies' Dec 24 files hold match; checked Dec 27, 2026).
"""

from collector import common
from collector.readers import filepoint

COMPANY = "Sound Income"
URL = "https://www.soundetfs.com/wp-content/uploads/data/TidalFG_Holdings_DIVY.csv"


def run():
    r = common.get(URL)
    if r.status_code != 200 or not r.text.lstrip("\ufeff").startswith("Date,Account"):
        raise RuntimeError(f"Sound Income file not available (HTTP {r.status_code})")
    return filepoint.collect(COMPANY, URL, r.text, set(common.funds_for(COMPANY)))
