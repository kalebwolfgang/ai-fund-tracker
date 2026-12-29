"""Messy company names in government files -> SEC company numbers, for living and gone companies alike (Dec 28, 2026). match(names, sic=None) returns {name: (cik, ...)}; sic = only companies of these industries; loose = a first word like Amazon is enough.
Clean the name (core_name), try it whole, then ever shorter beginnings, then without any spaces (the FDA writes Wrightmedicaltechnologyinc). Divisions that don't carry the owner's name are in HAND."""
import os
import re
import sys
from collections import defaultdict

HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(HERE, "gather"), os.path.join(HERE, "..")]
import news_names as nn
import pandas as pd
from collector.headlines import core_name

HAND = {"200406": "ethicon|depuy|janssen|biosense webster|cordis|codman|lifescan|ortho mcneil|centocor|actelion|acclarent|mentor worldwide|abiomed", "313616": "beckman coulter|cepheid|leica|radiometer|pall|iris", "40545": "ge healthcare|ge medical|ge oec|general electric medical|ge aviation|gehc",
        "310158": "schering|organon usa|merck sharp|merck", "10456": "baxter", "711404": "coopervision|coopersurgical", "885590": "bausch|valeant|salix", "78003": "wyeth|hospira|king pharms|warner lambert|parke davis|pharmacia", "310764": "howmedica|stryker|physio control|mako surgical", "10795": "bd|becton|carefusion", "318154": "immunex|onyx pharms", "882095": "kite|gilead", "14272": "bms|er squibb|bristol", "1800": "abbott|st jude medical|alere|abbott medical|advanced neuromodulation",
        "1613103": "medtronic|covidien|minimed", "885725": "boston scientific|btg", "97745": "fisher scientific|phadia|remel", "936468": "sikorsky", "101829": "pratt|raytheon|rockwell collins|hamilton sundstrand|goodrich|collins aerospace", "40533": "electric boat|gulfstream|bath iron|general dynamics|csra|national steel and shipbuilding", "1501585": "newport news|huntington ingalls|ingalls",
        "1133421": "northrop|orbital sciences|orbital atk", "202058": "l3|l 3|harris|aerojet|exelis", "1336920": "saic gemini|leidos", "731766": "optum|unitedhealth", "1071739": "health net", "49071": "humana", "12927": "boeing|insitu", "1140859": "amerisourcebergen|cencora", "216105": "3m|solventum"}
GENERIC = set("american united national general first global international advanced us the new north south western eastern pacific central federal applied universal standard premier medical health healthcare systems technology technologies pharma pharmaceuticals laboratories labs scientific surgical dental bio services group solutions energy power electric engineering construction industries products design data info network communications security research associates partners management".split())


LOOSE = set('''amazon oracle comcast cognizant visa marvell fedex citigroup citibank blackrock dell cvs aetna virtusa mastech syntel igate sapient ciber microsoft google facebook meta apple intel qualcomm nvidia paypal salesforce cisco vmware netflix adobe intuit linkedin twitter uber lyft airbnb tesla boeing honeywell caterpillar cummins deere pfizer merck amgen gilead genentech biogen regeneron
    moderna walmart walgreens lowes nike starbucks mcdonalds verizon tmobile sprint broadcom micron sandisk symantec autodesk citrix akamai expedia priceline ebay yahoo zillow doordash instacart robinhood coinbase snowflake databricks palantir servicenow workday splunk twilio okta zoom roku spotify medtronic danaher humana cigna anthem kforce hubspot wayfair chewy carvana schlumberger halliburton
    exxonmobil chevron conocophillips monsanto dupont corning xerox nasdaq equinix fiserv mastercard schwab barclays'''.split())


def match(names, sic=None, loose=False):
    c = pd.read_csv(os.path.join(HERE, "..", "data", "long", "companies.csv"), dtype=str); ind = {k.lstrip("0"): int(float(s)) // 100 for k, s in zip(c.cik, c.sic.fillna("0"))}
    t = {k: tuple(x.lstrip("0") for x in v if sic is None or ind.get(x.lstrip("0"), 0) in sic) for k, v in nn.table().items()}; t = {k: v for k, v in t.items() if v}
    full = lambda q: nn.short(" ".join(nn.LONGER.get(w, w) for w in q.split())); hand = {n: (k,) for k, v in HAND.items() for n in v.split("|")}; joined = defaultdict(tuple)
    for k, v in t.items():
        if len(k.replace(" ", "")) >= 9:
            joined[k.replace(" ", "")] = v
    out = {}
    for n in names:
        q = core_name(re.sub(r"[&,./()-]", " ", str(n))); w = q.split(); hit = ()
        for i in range(len(w), 0, -1):
            p = " ".join(w[:i])
            if p in hand:
                hit = hand[p]; break
            for z in (nn.short(p), full(p)):
                if z in t and (i == len(w) or i >= 2 and w[1] not in GENERIC or i == 1 and len(w[0]) >= 5 and w[0] not in GENERIC and all(x in GENERIC or x in {"usa", "inc", "corp", "ltd", "company", "co", "and"} for x in w[1:])):
                    hit = t[z]; break
            if hit:
                break
        if not hit and loose and w and w[0] in LOOSE:                              # AMAZON DEVELOPMENT CENTER U.S. is Amazon; only for names nobody else has
            hit = t.get(w[0], ()) or hand.get(w[0], ())
        if not hit and len(w) <= 2:
            j = "".join(w)
            for i in range(len(j), 8, -1):
                if j[:i] in joined:
                    hit = joined[j[:i]]; break
        if hit:
            out[n] = hit
    return out
