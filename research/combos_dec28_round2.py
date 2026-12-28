"""Round 2 (Dec 28, 2026). Round 1 showed one pattern: holding fewer stocks helped. This asks if that is real, and looks at how the money
is split. THIS LIST WAS SAVED TO GITHUB BEFORE ANY OF IT WAS RUN, but after seeing round 1, so it needs a higher bar than round 1.

If fewer stocks is a real effect, returns should climb smoothly from 30 stocks to 20, 15, 10, 7, 5, in both halves, and random picks
should NOT gain the same way.      cd research && python combos_dec28_round2.py [part parts]      results: combos_dec28_round2.csv
"""
import combos_dec28 as one
import kit
from combos_dec28 import *

one.FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "combos_dec28_round2.csv")
NEW = {}
for n in (5, 7, 10, 15, 20, 30):                # the same 8 settings (2 paces, 2 caps, 2 keep rules) at every size
    NEW[n] = []
    for st in (21, 42):
        for c in (3, 4):
            for k in (.7, .85):
                NEW[n].append(len(kit.VERSIONS))
                kit.VERSIONS.append(dict(size=n, cap=c, step=st, keep=k))
R = lambda s: random_team(BUYABLE & WIDE, 300 + s)
IDEAS = {f"{n} stocks each": (lambda n=n: account(L, versions=NEW[n])) for n in NEW}
for i, nm in enumerate(("strength", "fame", "managers")):
    IDEAS[f"{nm} alone"] = lambda i=i: account([L[i]])
    IDEAS[f"{nm} alone, 10 stocks"] = lambda i=i: account([L[i]], versions=NEW[10])
fr = lambda w: pick(L[1] + w * r01("all together"))
for w in (.25, .5, 1.):
    IDEAS[f"fame + results x{w}"] = lambda w=w: account([L[0], fr(w), L[2]])
IDEAS["10 stocks, fame + results"] = lambda: account([L[0], fr(.5), L[2]], versions=NEW[10])
IDEAS["10 stocks, 4th team: growing winners"] = lambda: account(L + [winners()], versions=NEW[10])
IDEAS["10 stocks, checked every month only"] = lambda: account(L, versions=[i for i in NEW[10] if kit.VERSIONS[i]["step"] == 21])
IDEAS["10 stocks, checked every 2 months only"] = lambda: account(L, versions=[i for i in NEW[10] if kit.VERSIONS[i]["step"] == 42])
for s in range(6):
    IDEAS[f"three random teams, 24 usual versions {s + 1}"] = lambda s=s: account([R(3 * s + j) for j in range(3)])
    IDEAS[f"three random teams, 10 stocks {s + 1}"] = lambda s=s: account([R(3 * s + j) for j in range(3)], versions=NEW[10])
for s in range(6):
    IDEAS[f"fame + something random {s + 1}"] = lambda s=s: account([L[0], pick(L[1] + .5 * np.clip(R(50 + s), 0, 1)), L[2]])
one.IDEAS = IDEAS

if __name__ == "__main__":
    one.main()
