"""Roundhill: one daily CSV covers every Roundhill fund.

https://www.roundhillinvestments.com/assets/data/FilepointRoundhill.40RU.RU_Holdings_MMDDYYYY.csv

The file name carries the date, so the reader looks for today's file and steps
back a day at a time. Same "Filepoint" format and next-day date rule as Amplify:
see filepoint.py.
"""

import datetime as dt

from collector import common
from collector.readers import filepoint

COMPANY = "Roundhill"
URL = "https://www.roundhillinvestments.com/assets/data/FilepointRoundhill.40RU.RU_Holdings_{}.csv"


def fetch():
    """Find the newest posted file (today, or up to 6 days back)."""
    day = common.today_eastern()
    for back in range(7):
        d = day - dt.timedelta(days=back)
        url = URL.format(d.strftime("%m%d%Y"))
        r = common.get(url)
        if r.status_code == 200 and r.text.lstrip("﻿").startswith("Date,Account"):
            return url, r.text
    raise RuntimeError("No Roundhill holdings file found in the last 7 days")


def run():
    url, text = fetch()
    return filepoint.collect(COMPANY, url, text, set(common.funds_for(COMPANY)))
