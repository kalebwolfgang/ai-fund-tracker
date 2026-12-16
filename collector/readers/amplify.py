"""Amplify: one CSV covers every Amplify fund (about 50); we keep our 9.

https://amplifyetfs.com/wp-content/uploads/feeds/AmplifyWeb.40XL.XL_Holdings.csv

The file name never changes; it is overwritten each night (around 11pm ET),
so each run saves a dated copy. Same "Filepoint" format and next-day date
rule as Roundhill: see filepoint.py.
"""

from collector import common
from collector.readers import filepoint

COMPANY = "Amplify"
URL = "https://amplifyetfs.com/wp-content/uploads/feeds/AmplifyWeb.40XL.XL_Holdings.csv"


def run():
    r = common.get(URL)
    if r.status_code != 200 or not r.text.lstrip("﻿").startswith("Date,Account"):
        raise RuntimeError(f"Amplify file not available (HTTP {r.status_code})")
    return filepoint.collect(COMPANY, URL, r.text, set(common.funds_for(COMPANY)))
