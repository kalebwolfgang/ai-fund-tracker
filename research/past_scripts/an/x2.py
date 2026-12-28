src=open('r1.py').read().split("for H_ in(3,5):")[0]; exec(src)
_o=sig
def sig2(i,L=5):
    s,q,con,qc,cr,cq,v5=_o(i,L); j=vfile.index.get_loc(days[i-L]); base=vfile.iloc[max(0,j-15):j+1].median(); w=vfile.reindex(days[i-L+1:i+1]); v=w.max()/base; v[w.notna().sum()<3]=np.nan; return s,q,con,qc,cr,cq,v
s0=pd.concat([pd.read_csv(f) for f in glob.glob(R+'data/market/stocks/*.csv')]); s0=s0[s0.currency=='USD']
Hh=s0.pivot_table(index='date',columns='id',values='high',aggfunc='last').reindex(index=days,columns=ids); Ll=s0.pivot_table(index='date',columns='id',values='low',aggfunc='last').reindex(index=days,columns=ids)
Hh=Hh.combine_first(P.reindex(days)).values; Ll=Ll.combine_first(P.reindex(days)).values; Pv=P.reindex(days).values; col={k:n for n,k in enumerate(ids)}
rules={'Snap-back':lambda s,q,c,qc,cr,cq,v:(q<=.2)&(O>=5),'Quiet laggard':lambda s,q,c,qc,cr,cq,v:(q<=.2)&(v<1.5)&(O>=2),'Small-fund':lambda s,q,c,qc,cr,cq,v:bs}
SG={i:sig2(i) for i in range(5,len(days)-2)}
def tr(j,b,hold,tp=None,sl=None,trail=None):
    p=Pv[b,j]; top=p
    for d in range(b+1,min(b+hold,len(days)-1)+1):
        if np.isnan(Pv[d,j]): return np.nan,0
        s=top*(1-trail) if trail else (p*(1-sl) if sl else None)
        if s and Ll[d,j]<=s: return s/p-1,d-b
        if tp and Hh[d,j]>=p*(1+tp): return tp,d-b
        top=max(top,Pv[d,j])
    return Pv[d,j]/p-1,d-b
def go(fn,hold,**k):
    a=[];sp=[];dd=[];w=[]
    for i in SG:
        if i+1+hold>=len(days): continue
        m=fn(*SG[i]).fillna(False).astype(bool)&held; z=[tr(col[x],i+1,hold,**k) for x in m[m].index]; z=[y for y in z if y==y and y[1]]
        r=np.array([x for x,_ in z]); g=np.array([x for _,x in z]); a.append(np.nanmean(r)); dd.append(g.mean()); sp.append(np.mean([C.SPY[days[i+1+x]]/C.SPY[days[i+1]]-1 for x in g])); w.append(np.nanpercentile(r,10))
    a,sp=np.array(a),np.array(sp); return '%+.1f vsSPY %+.1f (n%d, %.1fd, bad tenth %.0f)'%(a.mean()*100,(a-sp).mean()*100,len(a),np.mean(dd),np.mean(w)*100)
print('DECEMBER STOCKS')
for n,f in rules.items():
    print(n); 
    for h in(1,2,3,5,7,10): print('   hold %2d'%h,go(f,h))
    for lab,k in(('stop 5%',dict(sl=.05)),('stop 8%',dict(sl=.08)),('stop 10%',dict(sl=.10)),('take 5%',dict(tp=.05)),('take 10%',dict(tp=.10)),('take 15%',dict(tp=.15)),('trail 5%',dict(trail=.05)),('trail 8%',dict(trail=.08)),('take 10 stop 8',dict(tp=.1,sl=.08))): print('   5d',lab,go(f,5,**k))
