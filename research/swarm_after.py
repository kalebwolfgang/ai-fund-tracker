"""After the last test, for information only: is a quarter in the industry or finance rule better than simply leaving that quarter in SPY?      python swarm_after.py"""
from swarm_bench import *
import importlib.util
Z = (("2012-01-03", "2020-01-01"), ("2020-01-02", "2099"), ("2012-01-03", "2099")); ps = {}
for a in ("industry", "finance"):
    sp = importlib.util.spec_from_file_location(a, os.path.join(HERE_S, "swarm", a + ".py")); r = importlib.util.module_from_spec(sp); sp.loader.exec_module(r); P = Pack(a, full=True); ps[a] = P.team(r.score(P))
    if a == "industry":
        x = r.score(P); o = np.argsort(-np.where(np.isfinite(x) & P.OKD, x, -9), 1)[:, :10]; late = P.D > np.searchsorted(P.dates, "2020-01-01"); g = P.sic[o]; print("industry picks that are business services and software (SIC 73): early", round((g[~late] // 100 == 73).mean(), 2), "late", round((g[late] // 100 == 73).mean(), 2), "| utilities", round((P.etf[o] == "XLU").mean(), 3))
S = P.curve(P.spy); ps["SPY itself"] = S; ps["industry and finance, half each"] = side([ps["industry"], ps["finance"]], [.5, .5])
show = lambda n, p: print(f"{n:48}", " | ".join(f"{v[0]:+.1f} ({v[1]:.1f}) worst {worst(P, p, S, *z):.0f}" for z in Z for v in [against(P, p, S, *z)]))
show("tech accounts alone", P.tech)
for n, p in ps.items(): show("a quarter in " + n, side([P.tech, p], [.75, .25]))
