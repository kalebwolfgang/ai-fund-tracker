"""One-time check: which free stock price sources answer GitHub's servers?

Tries each source two ways (a plain script, and as a normal browser would ask)
for a US stock, a Korean stock and a smaller US stock, and saves what came back
to data/status/price_probe.json. Run by hand (Price source check workflow).
No API keys, no AI.
"""
import json
import os
import re
import time

import requests

from collector import common

TESTS = [("AAPL", "AAPL", "aapl.us", "AAPL:NASDAQ"), ("005930.KS", "005930", "005930.kr", "005930:KRX"),
         ("IRDM", "IRDM", "irdm.us", "IRDM:NASDAQ")]
BROWSER = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) "
                         "Chrome/131.0.0.0 Safari/537.36",
           "Accept": "text/html,application/json,*/*;q=0.8", "Accept-Language": "en-US,en;q=0.9"}
PLAIN = {"User-Agent": "ai-fund-tracker/1.0 (research; github.com/kalebwolfgang/ai-fund-tracker)"}


def price_from(name, text):
    """Pull one closing price out of what a source sent back, or None."""
    try:
        if name.startswith("yahoo_chart"):
            r = json.loads(text)["chart"]["result"][0]
            closes = [c for c in r["indicators"]["quote"][0]["close"] if c]
            return closes[-1] if closes else r["meta"].get("regularMarketPrice")
        if name == "stooq_csv":
            rows = [ln.split(",") for ln in text.strip().splitlines()[1:]]
            return float(rows[-1][4]) if rows else None
        if name == "nasdaq_api":
            rows = json.loads(text)["data"]["tradesTable"]["rows"]
            return float(rows[0]["close"].replace("$", "").replace(",", ""))
        if name == "cnbc_api":
            q = json.loads(text)["FormattedQuoteResult"]["FormattedQuote"][0]
            return float(str(q.get("last") or q.get("previous_day_closing")).replace(",", ""))
        if name == "google_finance":
            m = re.search(r'data-last-price="([\d.]+)"', text)
            return float(m.group(1)) if m else None
        if name in ("yahoo_page", "marketwatch_page"):
            m = re.search(r'"regularMarketPrice":\{"raw":([\d.]+)', text) or \
                re.search(r'<meta name="price" content="([\d.,]+)"', text) or \
                re.search(r'data-testid="qsp-price"[^>]*>([\d.,]+)<', text)
            return float(m.group(1).replace(",", "")) if m else None
    except Exception:
        return None
    return None


def sources(yahoo, nasdaq, stooq, google):
    return [
        ("yahoo_chart_q1", f"https://query1.finance.yahoo.com/v8/finance/chart/{yahoo}?range=5d&interval=1d"),
        ("yahoo_chart_q2", f"https://query2.finance.yahoo.com/v8/finance/chart/{yahoo}?range=5d&interval=1d"),
        ("yahoo_page", f"https://finance.yahoo.com/quote/{yahoo}/"),
        ("stooq_csv", f"https://stooq.com/q/d/l/?s={stooq}&i=d"),
        ("nasdaq_api", f"https://api.nasdaq.com/api/quote/{nasdaq}/historical?assetclass=stocks&limit=5"),
        ("cnbc_api", "https://quote.cnbc.com/quote-html-webservice/restQuote/symbolType/symbol?symbols=" + nasdaq +
         "&requestMethod=itv&noform=1&partnerId=2&fund=1&exthrs=1&output=json"),
        ("google_finance", f"https://www.google.com/finance/quote/{google}"),
        ("marketwatch_page", f"https://www.marketwatch.com/investing/stock/{nasdaq.lower()}"),
    ]


def main():
    out = {"checked_at": common.COLLECTED_AT, "results": []}
    for yahoo, nasdaq, stooq, google in TESTS:
        for name, url in sources(yahoo, nasdaq, stooq, google):
            for how, headers in (("plain", PLAIN), ("browser", BROWSER)):
                row = {"stock": yahoo, "source": name, "how": how, "url": url}
                try:
                    r = requests.get(url, headers=headers, timeout=20)
                    row.update(status=r.status_code, bytes=len(r.content), price=price_from(name, r.text),
                               start=r.text[:160].replace("\n", " "))
                except Exception as e:
                    row.update(status=None, error=str(e)[:200], price=None)
                out["results"].append(row)
                print(name, how, yahoo, row.get("status"), row.get("price"))
                time.sleep(1)
    summary = {}
    for r in out["results"]:
        k = r["source"] + " / " + r["how"]
        summary.setdefault(k, 0)
        summary[k] += 1 if r.get("price") else 0
    out["works"] = {k: f"{v} of {len(TESTS)}" for k, v in sorted(summary.items(), key=lambda kv: -kv[1])}
    # full answers for a closer look at the 3-month history
    out["raw"] = {}
    for sym in ("IRDM", "AAPL"):
        try:
            r = requests.get(f"https://query1.finance.yahoo.com/v8/finance/chart/{sym}?range=3mo&interval=1d",
                             headers=BROWSER, timeout=20)
            j = r.json()["chart"]["result"][0]
            out["raw"][sym] = {"meta": j["meta"], "timestamps": j.get("timestamp"),
                               "closes": j["indicators"]["quote"][0].get("close")}
        except Exception as e:
            out["raw"][sym] = {"error": str(e)[:300]}
    path = os.path.join(common.DATA, "status", "price_probe.json")
    with open(path, "w", encoding="utf-8") as f:
        json.dump(out, f, indent=1)
    print(json.dumps(out["works"], indent=1))


if __name__ == "__main__":
    main()
