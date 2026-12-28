"""The leads on February 2019 to January 2020, a year their rules never saw (Dec 28, 2026). Honest data. Before 2020 there are no fund reports or news here, so: stocks trading $5M+ a day at
$5+, and gone companies at $5+ (their trading isn't known). Strength is without its news part. One year proves little. SAVED BEFORE RUNNING.   cd research && python check_2019.py"""
import sys

import honest
from honest import *

k = honest.kit
usual = pd.DataFrame(np.nan_to_num(DOLLARS)).rolling(63, min_periods=60).median().values
seen = np.maximum.accumulate(np.where(RET != 0, np.arange(N)[:, None], 0), 0)
ok = (np.nan_to_num(CLOSE) > 5) & np.where(GONE, np.arange(N)[:, None] - seen <= 25, usual >= 5e6)
funds = "AGG AMLP BIL BND BSV CWB EMXC EWJ EWY EWZ FLRN FXI GDX GLD GLDM GOVT IAU IBB ICVT IEF IEI IGSB IJH IJR INDA IUSB IVW IWF IWM IWN IWO IXC IYR IYW JNK KRE LQD MBB MCHI MTUM PDBC PFF QQQ RSP SCHG SCHP SHY SJNK SMH SPSB SPTL SPTS SPY TFLO TIP TLH TLT USHY USMV VB VCSH VDE VGIT VGLT VGSH VGT VMBS VNQ VNQI VO VONG VTIP VUG XBI XLE XLF XLI XLK XLP XLRE XLU XLV XLY XOP".split()
ok[:, [STOCKS.index(s) for s in funds if s in STOCKS]] = False
if "managers" in sys.argv:         # only the half with the most active managers, by the first counts there are (early 2020, so a little hindsight about which stocks were popular)
    h = np.where(ok[day("2019-12-31")] | ok[day("2019-06-28")], HOLDERS[5], 0)
    ok &= h >= np.median(h[h > 0])
k.BUYABLE = ok
a, b = day("2019-02-01"), day("2020-01-31")
k.START, k.END = a, b
REL = np.cumsum(np.clip(k._rel, -.5, .7), 0)
LV = np.cumsum(np.log1p(np.clip(RET, -.95, 3)), 0)
r = lambda x: np.nan_to_num(pd.DataFrame(np.where(ok, x, np.nan)).rank(axis=1, pct=True).values, nan=.5)
half = REL - np.r_[np.full((126, M), np.nan), REL[:-126]]
year = np.r_[np.full((251, M), np.nan), REL[230:-21] - REL[:-251]]
G = np.full((N, M), np.nan)
for q in range(a, b + 1, 63):
    e, j = min(q + 63, N), np.where(ok[q])[0]
    y = np.add.reduceat(np.clip(k._rel[q - 260:q + 1, j], -.15, .15), np.arange(0, 261, 3), axis=0)
    z = (y - y.mean(0)) / (y.std(0) + 1e-9)
    d = np.sqrt((1 - np.clip(z.T @ z / len(z), -1, 1)) / 2)
    np.fill_diagonal(d, 0)
    lab = fcluster(linkage(squareform(d, checks=False), "ward"), len(j) // 14, "maxclust")
    for i in np.unique(lab):
        m = j[lab == i]
        G[q:e, m] = np.nanmean(half[q:e][:, m], 1)[:, None]
s = SPY_LEVEL[b] / SPY_LEVEL[a] - 1
say = lambda n, p: print(f"{n:24} {p[-1] - 1:+.1%}   against SPY {(p[-1] - 1 - s) * 100:+.1f}", flush=True)
print("stocks to choose from", int(ok[a:b].sum(1).mean()), "of them gone since", int(ok[a:b][:, GONE].sum(1).mean()), f"| SPY {s:+.1%}")
strong = r(year) + r(half) + r(LV - pd.DataFrame(LV).rolling(200).mean().values)
say("strength without news", account([rank(strong)]))
say("leaders", account([rank(r(half - G) + r(year))]))
say("leaders + strength", account([rank(strong), rank(r(half - G) + r(year))]))
for i in range(8):
    say(f"random {i + 1}", account([random_team(ok, 900 + i)]))
