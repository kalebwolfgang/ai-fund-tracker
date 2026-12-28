"""Does any number know the future split of its stock? (Made on Dec 28, 2026 after one did.)  For every number: the average rank, a year or more before the split, of the stocks that later split 2 for 1 or more, after what their
climb and size explain is NOT taken out; and the same for the stock's own number the year after the split. A leak shows as a rank near 0 or 1 before the split that jumps back after it."""
from all_buckets import *

ahead = SPLIT[DAYS] / np.maximum(SPLIT[np.minimum(DAYS + 504, N - 1)], 1e-9)            # how much it splits in the next 2 years
gone_by = SPLIT[np.maximum(DAYS - 504, 0)] / SPLIT[DAYS]
out = []
for b in BUCKETS:
    for n, x in files(b).items():
        a, c = x[ahead > 1.4], x[gone_by > 1.4]
        r, q = x[(ahead < .7)], x[gone_by < .7]
        out.append((abs(np.nanmean(a) - np.nanmean(c)) + abs(np.nanmean(r) - np.nanmean(q)), b, n, np.nanmean(a), np.nanmean(c), np.nanmean(r), np.nanmean(q)))
print("average rank: before a split / after it  |  before a reverse split / after it. Biggest changes first")
for z in sorted(out, reverse=True)[:14]:
    print(f"  {z[1]:9} {z[2]:44} {z[3]:.2f} / {z[4]:.2f}  |  {z[5]:.2f} / {z[6]:.2f}")
