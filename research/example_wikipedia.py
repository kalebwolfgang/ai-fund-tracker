"""An example of testing a new data source: do stocks do better after more people read their Wikipedia page? (No.)

    cd research && python example_wikipedia.py
"""
import os
import re

import numpy as np
import pandas as pd

from kit import *

OUTSIDE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "data", "outside")
views = pd.read_csv(os.path.join(OUTSIDE, "wiki_views.csv.xz")).set_index("article")
names = pd.read_csv(os.path.join(OUTSIDE, "wiki_map.csv"), keep_default_na=False)
plain = lambda s: re.sub(r"[-./]", "", s)
page = {plain(t): a for t, a in zip(names.ticker, names.article) if a in views.index}
v = np.full((views.shape[1], M), np.nan, np.float32)
for j, s in enumerate(STOCKS):
    if plain(s) in page:
        v[:, j] = views.loc[page[plain(s)]].values
v = pd.DataFrame(v)
month, year = v.rolling(28).median(), v.rolling(364, min_periods=180).median().shift(28)
more = (np.log(month + 3) - np.log(year + 3)).values
# the page counts of a day are public a day or two later, so day t only sees day t - 2
at = {d.strftime("%Y-%m-%d"): i for i, d in enumerate(pd.to_datetime(views.columns))}
X = np.array([more[at[d] - 2] if at.get(d, 0) >= 2 else np.full(M, np.nan) for d in DATES])
try_signal("more Wikipedia readers this month than usual", X)
