"""Does the earnings prediction (predict_report.py) work on companies it was not built on? The five of tech batch 2 that give forecasts. PYTHONPATH=. python predict_new_companies.py"""
import re
s=open('predict_report.py').read(); s=s[:s.index('    print("A BEATS')]; exec(s)
a["guess"]=fit(a,F,"extra",2014); t=a[a.guess.notna()]; N=["QCOM","NOW","ADBE","INTU","CRM"]
for n,q in (("new five",t[t.ticker.isin(N)]),("first fourteen",t[~t.ticker.isin(N)])):
    c=t.guess.abs().quantile(.75); u=q[q.guess.abs()>=c]; print(n,len(q),"right",round(100*((q.guess>0)==(q.extra>0)).mean()),"luck",luck(q.guess.to_numpy(),q.extra.to_numpy()),"surest",len(u),round(100*((u.guess>0)==(u.extra>0)).mean()),"miss usual",round(q.extra.abs().mean(),2),"ours",round((q.extra-q.guess).abs().mean(),2))
print(t[t.ticker.isin(N)].groupby("ticker").apply(lambda q:(len(q),round(100*((q.guess>0)==(q.extra>0)).mean()))))
b2="EMC YHOO ADBE QCOM CRM HPQ NOW VMW ADP INTU".split(); z=x[x.ticker.isin(b2)]
print(len(z), z["words weaker"].eq(1).sum()); w=z[z["1y_vs_spy"].notna()]
for h,q in (("all",w),("before",w[w.filed<"2015-06"]),("since",w[w.filed>="2015-06"])): print(h,q.groupby("words weaker")["1y_vs_spy"].agg(["count","mean","median"]).round(1).to_string())
f=x[x["forecast drop"].notna()&x["1y_vs_spy"].notna()&~x.ticker.isin(["AAPL","GOOGL"])]
print(f[f["forecast drop"]==1].groupby("ticker")["own"].agg(["count","mean"]).round(0).to_string())
old=a[~a.ticker.isin(N)].copy(); new=a[a.ticker.isin(N)].copy(); d=pd.concat([old,new]); 
out=[]
for y in range(2014,2027):
    k=pd.concat([old[old.filed.str[:4].astype(int)<y], new[new.filed.str[:4].astype(int)==y]]); g=fit(k,F,"extra",y,y); out.append(g[g.index.isin(new.index)].dropna())
g=pd.concat(out); q=new.loc[g.index].assign(guess=g); u=q[q.guess.abs()>=q.guess.abs().quantile(.75)]; print("learned from the first 14 only:",len(q),"right",round(100*((q.guess>0)==(q.extra>0)).mean()),"luck",luck(q.guess.to_numpy(),q.extra.to_numpy()),"surest",len(u),round(100*((u.guess>0)==(u.extra>0)).mean()),"usual miss",round(q.extra.abs().mean(),2),"ours",round((q.extra-q.guess).abs().mean(),2))
