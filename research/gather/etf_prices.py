"""Daily prices since 2017 of broad and industry ETFs, for testing rotation between them. By hand: Actions > Research data > script: etf_prices.
From the same source as the tracker's own prices (Yahoo Finance, collector/market.py). SAVES data/outside/etf_prices.csv.xz: day, etf, close, dividend.

THE LIST was made before any test: every sector and industry fund of the big companies that already existed in January 2018, the losers too
(airlines, solar, oil services), not the ones that did well. Industry funds that closed since are missing; few of the big ones did."""
import os
import time

import pandas as pd

import sys
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..")
sys.path.insert(0, ROOT)
from collector import market

ETFS = """SPY QQQ IWM MDY RSP MTUM QUAL USMV VLUE IWF IWD XLB XLC XLE XLF XLI XLK XLP XLRE XLU XLV XLY
SMH SOXX IGV SKYY CIBR HACK FDN IYZ VOX SOCL ROBO BOTZ FINX IPAY IXN ARKK ARKG IBB XBI IHI IHF XPH IHE XHE XHS KBE KRE KIE IAI KBWB KCE
ITA XAR PPA IYT XTN JETS ITB XHB XRT PEJ PBJ IYK XOP OIH IEO AMLP TAN ICLN PBW FAN URA NLR LIT GDX GDXJ SIL COPX XME SLX REMX PICK WOOD MOO VAW
GRID PAVE PHO CGW IGF IFRA VNQ REZ REM MORT TLT IEF LQD HYG GLD SLV DBC USO UUP EEM EFA EWJ EWG EWU EWY EWT EWZ INDA MCHI KWEB FXI ASHR EWW""".split()
rows, missed = [], []
for s in ETFS:
    for n in range(4):
        try:
            got, events, cur = market.fetch(s, "10y")
            div = {d: v for d, kind, v in events if kind == "dividend"}
            rows += [(r["date"], s, r["close"], div.get(r["date"], "")) for r in got if r["date"] >= "2017-01-01"]
            break
        except market.SlowDown:
            time.sleep(60)
        except Exception as e:
            print(s, type(e).__name__, str(e)[:100])
            time.sleep(2)
    else:
        missed.append(s)
    time.sleep(market.PAUSE)
x = pd.DataFrame(rows, columns=["day", "etf", "close", "dividend"]).drop_duplicates(["day", "etf"]).sort_values(["etf", "day"])
x.to_csv(os.path.join(ROOT, "data", "outside", "etf_prices.csv.xz"), index=False, lineterminator="\n", compression={"method": "xz", "preset": 9})
f = x.groupby("etf").day.agg(["min", "max", "size"])
print(len(f), "ETFs; missed", missed, "| starting after Jan 2018:", f[f["min"] > "2018-01-31"].to_string())
