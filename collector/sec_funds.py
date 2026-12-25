"""Seven years of what US funds held, from the SEC, for testing ideas about funds buying.

Run by hand only (GitHub: Actions > SEC fund history > Run workflow). Nothing here feeds the daily site.

  step 1   python -m collector.sec_funds pull 2024q1     one SEC quarter -> a small file in sec_work/ (not saved in the repo)

Source: SEC Form N-PORT data sets, https://www.sec.gov/data-research/sec-markets-data/form-n-port-data-sets
(public, October 2019 on). Every US mutual fund and ETF reports each holding for the last month of its own
fiscal quarter, and the report becomes public about 60 days later. FILING_DATE is when a report could first be
known: a test may only use reports filed before the pretend trade. Funds that later closed and stocks that later
failed are in here, so past winners are not over-represented. Plain Python and pandas, no AI.
"""
import os
import sys
import time
import zipfile

import pandas as pd
import requests

from collector.sec_shares import HEADERS

URL = "https://www.sec.gov/files/dera/data/form-n-port-data-sets/{q}_nport.zip"
WORK = "sec_work"


def download(q):
    os.makedirs(WORK, exist_ok=True)
    path = os.path.join(WORK, f"{q}.zip")
    for attempt in range(5):
        r = requests.get(URL.format(q=q), headers=HEADERS, timeout=120, stream=True)
        if r.status_code == 403:
            raise SystemExit("the SEC refused the request (403); stopping, not working around it")
        if r.status_code == 200:
            with open(path, "wb") as f:
                for part in r.iter_content(1 << 20):
                    f.write(part)
            if zipfile.is_zipfile(path):
                return path
        print(q, "try", attempt + 1, r.status_code)
        time.sleep(30)
    raise SystemExit(f"{q}: could not be downloaded")


def table(z, name, columns, chunks=None):
    found = [n for n in z.namelist() if os.path.basename(n).upper().split(".")[0] == name]
    if not found:
        raise SystemExit(f"no {name} in {z.namelist()}")
    return pd.read_csv(z.open(found[0]), sep="\t", dtype=str, usecols=lambda c: c.upper() in columns, chunksize=chunks,
                       quoting=3, on_bad_lines="skip", encoding="utf-8", encoding_errors="replace")


def pull(q):
    path = download(q)
    z = zipfile.ZipFile(path)
    print(q, f"{os.path.getsize(path) / 1e6:.0f} MB", {i.filename: round(i.file_size / 1e6) for i in z.infolist()})
    sub = table(z, "SUBMISSION", {"ACCESSION_NUMBER", "FILING_DATE", "SUB_TYPE", "REPORT_DATE", "REPORT_ENDING_PERIOD"})
    reg = table(z, "REGISTRANT", {"ACCESSION_NUMBER", "CIK", "REGISTRANT_NAME"})
    info = table(z, "FUND_REPORTED_INFO", {"ACCESSION_NUMBER", "SERIES_NAME", "SERIES_ID", "NET_ASSETS", "SALES_FLOW_MON1", "SALES_FLOW_MON2", "SALES_FLOW_MON3",
                                          "REDEMPTION_FLOW_MON1", "REDEMPTION_FLOW_MON2", "REDEMPTION_FLOW_MON3", "REINVESTMENT_FLOW_MON1",
                                          "REINVESTMENT_FLOW_MON2", "REINVESTMENT_FLOW_MON3"})
    funds = sub.merge(reg, on="ACCESSION_NUMBER", how="left").merge(info, on="ACCESSION_NUMBER", how="left")
    print(funds.head(3).T.to_string())
    funds["n"] = range(len(funds))
    number = dict(zip(funds.ACCESSION_NUMBER, funds.n))
    parts, seen = [], 0
    want = {"ACCESSION_NUMBER", "HOLDING_ID", "ISSUER_NAME", "ISSUER_TITLE", "ISSUER_CUSIP", "BALANCE", "UNIT", "CURRENCY_CODE", "CURRENCY_VALUE",
            "PERCENTAGE", "PAYOFF_PROFILE", "ASSET_CAT", "INVESTMENT_COUNTRY"}
    for c in table(z, "FUND_REPORTED_HOLDING", want, chunks=1_000_000):
        if not seen:
            print(c.head(3).T.to_string())
        seen += len(c)
        c = c[(c.ASSET_CAT == "EC") & (c.UNIT == "NS") & (c.PAYOFF_PROFILE.str.upper() == "LONG")]
        cusip = c.ISSUER_CUSIP.fillna("").str.strip().str.upper()
        c = c[cusip.str.fullmatch(r"[0-9A-Z]{9}") & ~cusip.str.fullmatch(r"0+") & (cusip != "999999999")]
        parts.append(pd.DataFrame({"n": c.ACCESSION_NUMBER.map(number), "holding": pd.to_numeric(c.HOLDING_ID), "cusip": c.ISSUER_CUSIP.str.strip().str.upper(),
                                   "name": c.ISSUER_NAME, "shares": pd.to_numeric(c.BALANCE, errors="coerce"), "value": pd.to_numeric(c.CURRENCY_VALUE, errors="coerce"),
                                   "pct": pd.to_numeric(c.PERCENTAGE, errors="coerce"), "country": c.INVESTMENT_COUNTRY}))
    h = pd.concat(parts, ignore_index=True)
    h = h[(h.shares > 0) & (h.value > 0) & h.n.notna()]
    tick = []
    for c in table(z, "IDENTIFIERS", {"HOLDING_ID", "IDENTIFIER_TICKER"}, chunks=2_000_000):
        c = c[c.IDENTIFIER_TICKER.notna()]
        tick.append(pd.DataFrame({"holding": pd.to_numeric(c.HOLDING_ID), "ticker": c.IDENTIFIER_TICKER.str.strip().str.upper()}))
    h = h.merge(pd.concat(tick).drop_duplicates("holding"), on="holding", how="left")
    stocks = h.groupby("cusip").agg(name=("name", lambda s: s.mode().iat[0] if len(s.mode()) else ""), ticker=("ticker", lambda s: s.mode().iat[0] if len(s.mode()) else ""),
                                    country=("country", lambda s: s.mode().iat[0] if len(s.mode()) else "")).reset_index()
    rows = h.groupby(["n", "cusip"], as_index=False)[["shares", "value", "pct"]].sum()
    rows = rows.astype({"n": "int32", "shares": "float64", "value": "float32", "pct": "float32"})
    rows.to_parquet(os.path.join(WORK, f"{q}_rows.parquet"), compression="zstd")
    stocks.to_parquet(os.path.join(WORK, f"{q}_stocks.parquet"), compression="zstd")
    funds.to_parquet(os.path.join(WORK, f"{q}_funds.parquet"), compression="zstd")
    os.remove(path)
    print(q, "holdings read", seen, "| stock lines kept", len(rows), "| reports", len(funds), "| stocks", len(stocks), "| with a ticker", int((stocks.ticker != "").sum()),
          "| MB", {f: round(os.path.getsize(os.path.join(WORK, f)) / 1e6, 1) for f in os.listdir(WORK) if f.startswith(q)})


if __name__ == "__main__":
    if sys.argv[1] == "pull":
        pull(sys.argv[2])
