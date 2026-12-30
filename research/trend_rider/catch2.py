import importlib,sys; sys.argv=['x']
exec(open('r4run.py').read().split("if __name__")[0])
s=open('../past_scripts/hist/load.py').read(); exec(s[s.index('TH={'):s.index('def rd(')]); w=open('../past_scripts/hist/waves2.py').read(); ns={'TH':TH}; exec(w[w.index('TH2=dict'):w.index('W.sort')],ns); TH2,W=ns['TH2'],ns['W']
out=pickle.load(open(B+'catch.pkl','rb')); W=[x for x in sorted(W,key=lambda x:x[1]) if x[2]>='2012-09']; assert len(W)==len(out)
import csv
co={r['k']:r for r in csv.DictReader(open('../../data/long/companies.csv'))}
KS=pickle.load(open('/tmp/lab_wide.pkl','rb'))['keep']; names=[set(co[KS[u]]['symbols'].split())|{co[KS[u]]['symbol']} for u in use]
for tc,n in((True,10),(True,20),(False,30)):
    H=np.zeros((N,len(use)),np.float32)
    for o in range(0,21,3):
        rec=[]; acct(PR,'none',tc,n,o,None,rec=rec)
        for i,(t,p) in enumerate(rec): H[t+1:(rec[i+1][0]+1 if i+1<len(rec) else N),p]+=1/7/n
    con=(H[:-1]*R[1:]); T=0;ok=0;rows=[]
    inn=np.zeros((N,len(use)),bool)
    for (k,_,_),o in zip(W,out):
        if len(o)<6: continue
        T+=1; S=[j for j,q in enumerate(names) if q&set(TH2[k].split())]; a,b=day(o[3]),day(o[4]); inn[a:b+1,S]=True; h=H[a:b,S].sum(1); 
        if (h>=.03).sum()>=42: ok+=1; rows.append((k,o[3][:7],round(float(h.mean())*100),round(float(con[a:b,S].sum())*100)))
    tot=con[a0:].sum(); z=(con*inn[:-1])[a0:].sum(); wt=(H[:-1]*inn[:-1])[a0:].sum()/(H[a0:].sum())
    print('\ntech' if tc else '\nall',n,'trends',T,'held 2+ months with 3%+ of the money',ok,'| sum of daily gains',round(tot*100),'of it in listed trends while climbing',round(z*100),'which had this share of the money',round(float(wt),2)); print(rows)
    c=con[a0:].sum(0); o=np.argsort(-c)[:12]; print('biggest helpers',[(SYM[j],round(float(c[j])*100)) for j in o])
    last=[t for t in PR if t>=N-25][-1]
