"""Temporary: what does each new fund's source send to GitHub's servers?"""
import json, os, re, time
import requests
from collector import common
SS = "https://www.ssga.com/us/en/intermediary/library-content/products/fund-data/etfs/us/"
TR = "https://www.troweprice.com/financial-intermediary/us/en/investments/etfs/{}.html"
CG = "https://www.capitalgroup.com"
U = {}
for t in "xlf kre kie xle xop xhb xrt xlp xlre xlu xlv xtn".split():
    U[f"ss_{t}.xlsx"] = SS + f"holdings-daily-us-en-{t}.xlsx"
    U[f"ssnav_{t}.xlsx"] = SS + f"navhist-us-en-{t}.xlsx"
for n in ("financials-etf", "health-care-etf", "natural-resources-etf"):
    U[f"tr_{n}.html"] = TR.format(n)
U["cg_CGUS.html"] = CG + "/individual/investments/exchange-traded-funds/holdings?view=ind&etf=CGUS"
U["cg_details.html"] = CG + "/individual/investments/exchange-traded-funds/details?etf=CGUS"
U["cg_adv.html"] = CG + "/advisor/investments/exchange-traded-funds/details/cgus"
U["davis.html"] = "https://davisetfs.com/etfs/financial"
U["davis_dl.bin"] = "https://davisetfs.com/etfs/financial/holdings_download"
U["cs_csre.html"] = "https://www.cohenandsteers.com/funds/real-estate-active-etf/"
U["cs_etfs.html"] = "https://www.cohenandsteers.com/funds/?type=etf"
U["jpm_list.json"] = "https://am.jpmorgan.com/FundsMarketingHandler/fund-explorer?country=us&role=adv&productType=N_ETF&language=en&userLoggedIn=false"
os.makedirs("tryout", exist_ok=True)
out = {}
for f, u in U.items():
    try:
        r = requests.get(u, headers=common.HEADERS, timeout=60)
        out[f] = [r.status_code, r.headers.get("content-type", ""), len(r.content), r.url]
        open("tryout/" + f, "wb").write(r.content[:6_000_000])
    except Exception as e:
        out[f] = [type(e).__name__, str(e)[:200]]
    print(f, out[f])
    time.sleep(1)
json.dump(out, open("tryout/_index.json", "w"), indent=1)
