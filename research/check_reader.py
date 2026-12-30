"""How well does the script read the forecasts of the 96 tech companies read by hand? (Dec 29, 2026)      python check_reader.py"""
import sys; sys.argv=["x"];  from tech_numbers import *
BX=ROOT+"/data/labels/report_numbers_script/"; o=[]
for t in pd.read_csv(ROOT+"/data/labels/tech_buckets.csv").ticker:
    try: a=read(t); a.to_csv(BX+t+".csv",index=False)
    except Exception as e: print(t,str(e)[:60]); continue
    h=ROOT+f"/data/labels/report_cards/{t}.csv"
    if not os.path.exists(h): continue
    b=pd.read_csv(h)
    if "promise" not in b: continue
    b=b[b.filed>="2010-06"]; m=b.merge(a[["filed","promise"]],on="filed",how="left",suffixes=("","_s")); ok=abs(m.promise_s/m.promise-1)<.02; o.append((t,m.promise.notna().sum(),ok.sum(),(m.promise.notna()&m.promise_s.notna()&~ok).sum(),(m.promise.isna()&m.promise_s.notna()).sum()))
o=pd.DataFrame(o,columns=["t","hand","same","wrong","script only"]); print(o.sum(numeric_only=True).to_dict()); print(o[(o.hand>8)&(o.same<.75*o.hand)].to_string())
