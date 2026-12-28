"""Does the Fed's rate matter for the live account? (Kaleb's idea, Dec 28, 2026.) Set before looking: the rate is "rising" or "falling" when the target
is higher or lower than 126 trading days before, seen a day late, else "flat". Two rules: sit in SPY while it rises, or while it falls.
Only about 5 stretches of rising or falling fit in these years, so this can suggest, not prove."""
import os

import numpy as np
import pandas as pd

from kit import *

f = pd.read_csv(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "data", "outside", "fed_rate.csv"))
hi = f.set_index("day").high.reindex(sorted(set(f.day) | set(DATES))).ffill().reindex(DATES).shift(1).values
move = np.sign(np.nan_to_num(hi - np.r_[np.full(126, np.nan), hi[:-126]]))[START:END + 1]
L = live_teams()
for name, p in (("three teams", now()), ("strength", account([L[0]])), ("fame", account([L[1]])), ("managers", account([L[2]]))):
    r, s = np.diff(np.log(p)), np.diff(np.log(BASE))
    print(f"{name:12}", " | ".join(f"{n}: {(r - s)[move[:-1] == k].mean() * 252 * 100:+5.1f} a year ({(move[:-1] == k).sum()} days, {int((np.diff((move[:-1] == k).astype(int)) == 1).sum() + (move[0] == k))} stretches)" for k, n in ((1, "rising"), (0, "flat"), (-1, "falling"))))
    if name == "three teams":
        for k, n in ((1, "rising"), (-1, "falling")):
            away = move[:-1] == k
            q = np.r_[1, np.exp(np.cumsum(np.where(away, s, r) - .003 * np.r_[0, np.abs(np.diff(away.astype(int)))]))]
            show(f"  sit in SPY while the rate is {n}", q)
