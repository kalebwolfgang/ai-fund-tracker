"""Temporary, run by hand: daily prices since 2018 for testing trade rules. Never saved in the repo."""
import lzma
import sys
import time

from collector import market

part, parts = int(sys.argv[1]), int(sys.argv[2])
want = open("tick.txt").read().split()[part::parts]
t0, n, bad = time.time(), 0, []
with lzma.open(f"px8_{part}.csv.xz", "wt", encoding="utf-8", preset=4) as f:
    for s in want:
        if time.time() - t0 > 80 * 60:
            bad.append(s)
            continue
        for a in range(4):
            try:
                got, events, cur = market.fetch(s, "10y")
                paid = {d: v for d, k, v in events if k == "dividend"}
                if cur == "USD" or s.startswith("^"):
                    for r in got:
                        if r["date"] >= "2018-01-01" and r["close"]:
                            f.write(f"{s},{r['date']},{r['open']},{r['high']},{r['low']},{r['close']},{r['volume']},{paid.get(r['date'], '')}\n")
                    n += 1
                break
            except market.SlowDown:
                time.sleep(45)
            except Exception as e:
                if a >= 1:
                    bad.append(f"{s}:{type(e).__name__}")
                    break
                time.sleep(1)
        time.sleep(market.PAUSE)
print(n, "of", len(want), round(time.time() - t0), "s", len(bad), bad[:30])
