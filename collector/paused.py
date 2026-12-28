"""Which pretend strategies are paused. Since Dec 27, 2026 only one pretend account (collector/votes.py) is
being tested, so everything else is.

Paused means no new pretend trades. Everything the strategies are made of is still collected and worked out
every day (fund files, prices, headlines, all trend scores), no record is deleted, and trades that were
already open play out and are scored. To switch one back on, take its name out of OFF.

  signals  collector/paper.py     combos  collector/combos.py     baskets  collector/baskets.py
  trends   collector/trends.py, the first pretend account         niches   collector/niches.py, the second

The two trend accounts were switched off before their first orders filled. Those orders are kept in
data/paper/never_filled.csv, so neither account can start with old orders later.
"""
SINCE = "2026-12-27"
OFF = {"signals", "combos", "baskets", "trends", "niches"}


def off(name):
    return name in OFF
