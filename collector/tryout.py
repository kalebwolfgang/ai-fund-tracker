"""Temporary: what does each new fund's source send to GitHub's servers?"""
import json, os, re, time
import requests
from collector import common
SS = "https://www.ssga.com/us/en/intermediary/library-content/products/fund-data/etfs/us/"
TR = "https://www.troweprice.com/financial-intermediary/us/en/investments/etfs/{}.html"
CG = "https://www.capitalgroup.com"
U = {}
A = CG + "/api/investments/investment-service/v1/etfs/"
for t in ("CGUS", "CGDV", "CGGR"):
    U[f"cg_{t}.xlsx"] = A + f"{t.lower()}/download/daily-holdings?audience=individual&redirect=true"
    U[f"cg2_{t}.xlsx"] = A + f"{t}/download/daily-holdings?audience=advisor&redirect=true"
    U[f"cgd_{t}.html"] = CG + f"/individual/investments/exchange-traded-funds/details/{t.lower()}"
W = "https://www.cohenandsteers.com/wp-content/themes/cohen-steers/js/"
for n in ("site.js", "load.js", "scripts.js"):
    U["cs_" + n] = W + n
U["cs_ajax.txt"] = "https://www.cohenandsteers.com/wp-json/wp/v2/funds/15098"
J = "https://am.jpmorgan.com/FundsMarketingHandler/product-data?cusip={}&country=us&role=adv&language=en"
for c in ("46641Q167", "46641Q126", "46641Q142", "46654Q104", "46641Q118", "46641Q134"):
    U[f"jpm_{c}.json"] = J.format(c)
U["jpm_java.html"] = "https://am.jpmorgan.com/us/en/asset-management/adv/products/jpmorgan-active-value-etf-etf-shares-46641q167"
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
