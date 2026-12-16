"""One-time reachability check: can GitHub's servers reach each company's data?

Sends ONE plain request per company (no retries, no tricks) and records what
came back. A bot check (Cloudflare, Vercel, Akamai, etc.) counts as blocked.

Run with:  python -m collector.probe
"""

import json
import os
import re
import time

import requests

from collector import common

TESTS = [
    ("Roundhill", "https://www.roundhillinvestments.com/"),
    ("KraneShares", "https://kraneshares.com/csv/12_15_2026_koid_holdings.csv"),
    ("Amplify", "https://amplifyetfs.com/wp-content/uploads/feeds/AmplifyWeb.40XL.XL_Holdings.csv"),
    ("Alger", "https://www.alger.com/AlgerETFDailyHoldings/Daily_Holdings_Alger_AI_Enablers_%26_Adopters_ETF.csv"),
    ("Franklin Templeton", "https://www.franklintempleton.com/investments/options/exchange-traded-funds"),
    ("Janus Henderson", "https://www.janushenderson.com/en-us/investor/"),
    ("TCW", "https://www.tcw.com/data/portfolio/holdings/AIFD_hold.csv"),
    ("T. Rowe Price", "https://www.troweprice.com/financial-intermediary/us/en/investments/etfs/technology-etf.html"),
    ("Baron", "https://www.baroncapitalgroup.com/"),
    ("Goldman Sachs", "https://am.gs.com/en-us/institutions/funds"),
    ("JPMorgan", "https://am.jpmorgan.com/FundsMarketingHandler/excel?type=dailyETFHoldings&cusip=46654Q732"
                 "&country=us&role=adv&fundType=N_ETF&locale=en-US&isUnderlyingHolding=false&isProxyHolding=false"),
    ("Neuberger Berman", "https://www.nb.com/api/marketing/downloadetfdetailedholdingsxls?compositecode=3632"),
    ("Matthews", "https://www.matthewsasia.com/funds/etfs/"),
    ("BlackRock", "https://www.ishares.com/us/product-screener/product-screener-v3.1.jsn"),
    ("Fidelity", "https://fundresearch.fidelity.com/prospectus/eproredirect?clientId=Fidelity&applicationId=ETF"
                 "&securityIdType=CUSIP&critical=N&securityId=316092220"),
    ("First Trust", "https://www.ftportfolios.com/Retail/Etf/EtfHoldings.aspx?Ticker=FTXL"),
    ("Invesco", "https://dng-api.invesco.com/cache/v1/accounts/en_US/shareclasses/46137V647/holdings/fund"
                "?idType=cusip&productType=ETF"),
    ("State Street", "https://www.ssga.com/us/en/intermediary/library-content/products/fund-data/etfs/us/"
                     "holdings-daily-us-en-xlk.xlsx"),
    ("VanEck", "https://www.vaneck.com/us/en/investments/semiconductor-etf-smh/downloads/holdings/"),
]

BOT_SIGNS = ["Just a moment", "Security Checkpoint", "Access Denied", "captcha", "Attention Required",
             "Request unsuccessful", "bot detection", "Pardon Our Interruption"]


def check(url):
    try:
        r = requests.get(url, headers=common.HEADERS, timeout=60)
    except Exception as e:
        return {"result": "error", "detail": f"{type(e).__name__}: {e}"[:200]}
    head = r.text[:3000] if "text" in r.headers.get("content-type", "") or "json" in r.headers.get("content-type", "") else ""
    title = re.search(r"<title>(.*?)</title>", head, re.S | re.I)
    sign = next((s for s in BOT_SIGNS if s.lower() in head.lower()), None)
    if sign or r.status_code in (403, 429):
        result = "BLOCKED"
    elif r.status_code == 200:
        result = "ok"
    else:
        result = f"other ({r.status_code})"
    return {
        "result": result,
        "status": r.status_code,
        "server": r.headers.get("server", ""),
        "type": r.headers.get("content-type", "")[:40],
        "bytes": len(r.content),
        "title": title.group(1).strip()[:80] if title else "",
        "bot_sign": sign or "",
    }


def main():
    out = {"run": common.COLLECTED_AT, "results": {}}
    for company, url in TESTS:
        out["results"][company] = check(url)
        print(f"{company:20s} {json.dumps(out['results'][company])}")
        time.sleep(2)
    path = os.path.join(common.DATA, "status", "probe.json")
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        json.dump(out, f, indent=2)


if __name__ == "__main__":
    main()
