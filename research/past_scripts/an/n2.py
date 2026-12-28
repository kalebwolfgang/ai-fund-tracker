src=open('r1.py').read().split("for H_ in(3,5):")[0]; exec(src)
_o=sig
def sig(i,L=5):
    s,q,con,qc,cr,cq,v5=_o(i,L); j=vfile.index.get_loc(days[i-L]); base=vfile.iloc[max(0,j-15):j+1].median(); w=vfile.reindex(days[i-L+1:i+1]); v=w.max()/base; v[w.notna().sum()<3]=np.nan; return s,q,con,qc,cr,cq,v
print('STOCKS, December')
def last1(i): 
    w=vfile.reindex([days[i]]).iloc[0]; j=vfile.index.get_loc(days[i]); b=vfile.iloc[max(0,j-15):j].median(); return w/b
cur={}
def wrap(fn):
    def g(*a): return fn(*a)
    return g
def run2(name,fn,H_=5):
    o=[]
    for i in range(5,len(days)-H_-1):
        m=fn(i).fillna(False).astype(bool)&held; b,e_=days[i+1],days[i+1+H_]; f=peer(b,e_).reindex(ids); f=f.clip(f.quantile(.01),f.quantile(.99)); f=f-f[held].mean(); x=f[m].dropna()
        if len(x)<4: continue
        o.append((x.mean(),(P.loc[e_]/P.loc[b]-1)[x.index].mean(),C.SPY[e_]/C.SPY[b]-1,C.QQQ[e_]/C.QQQ[b]-1,len(x)))
    z=pd.DataFrame(o,columns='p r s q n'.split()); k=len(z)//2
    print('  %-50s H%d n~%3d | vs peers %+.1f (ahead %d/%d; %+.1f, %+.1f) | raw %+.1f SPY %+.1f QQQ %+.1f both %d/%d'%(name,H_,z.n.mean(),z.p.mean()*100,(z.p>0).sum(),len(z),z.p[:k].mean()*100,z.p[k:].mean()*100,z.r.mean()*100,z.s.mean()*100,z.q.mean()*100,((z.r>z.s)&(z.r>z.q)).sum(),len(z)))
r1=lambda i:peer(days[i-1],days[i]).reindex(ids)
# pair twin: most correlated stock (first 12 days only used for later starts): use correlation on days up to i
def twin(i,L=5):
    w=P.iloc[max(0,i-14):i+1].pct_change(fill_method=None).iloc[1:]; k=[c for c in ids if held[c] and O[c]>=1 and w[c].notna().all()]; X=w[k]; X=(X-X.mean())/X.std(); c=np.corrcoef(X.values.T); np.fill_diagonal(c,-1); j=c.argmax(1); mx=c.max(1); rr=(P.iloc[i]/P.iloc[i-L]-1)[k].values; gap=pd.Series(rr-rr[j],index=k); gap[mx<.85]=np.nan; return gap.reindex(ids)
for H_ in(3,5):
    run2('busy day, price barely moved (volume 2x+)',lambda i:(last1(i)>=2)&(r1(i).abs()<.01)&(O>=1),H_)
    run2('busy day, price up',lambda i:(last1(i)>=2)&(r1(i)>.02)&(O>=1),H_)
    run2('very quiet day (volume under 0.6x)',lambda i:(last1(i)<.6)&(O>=1),H_)
    if H_==3: pass
    def tw(i):
        if i<9: return pd.Series(False,index=ids)
        g=twin(i); return g<=g.quantile(.1)
    run2('fell behind its closest look-alike stock',tw,H_)
# unfinished orders
print('UNFINISHED ORDERS: does a manager keep buying?')
D3=['2026-12-16','2026-12-17','2026-12-18','2026-12-21','2026-12-22','2026-12-23']; X=E[E.act&~E.fund.isin(SW)].copy(); X['s']=np.where((X.chg>.02),1,np.where(X.chg<-.02,-1,0)); pv=X.pivot_table(index=['fund','security_id'],columns='d',values='s',aggfunc='last').reindex(columns=D3)
a=[];b0=[]
for x,y in zip(D3,D3[1:]): 
    m=pv[[x,y]].dropna(); a+=list(m[y][m[x]==1]); b0+=list(m[y][m[x]==0]); 
a=np.array(a);b0=np.array(b0); print('   after a buy day: buys again next day %.0f%% (sells %.0f%%), n=%d | after no trade: buys %.1f%%'%((a==1).mean()*100,(a==-1).mean()*100,len(a),(b0==1).mean()*100))
ent={'2026-12-17':'2026-12-18','2026-12-18':'2026-12-21','2026-12-21':'2026-12-22'}; out={'2nd day in a row':[], 'first day only':[]}; raw={'2nd day in a row':[], 'first day only':[]}
for x,y in zip(D3,D3[1:]):
    if y not in ent: continue
    f=peer(ent[y],last).reindex(ids); f=f.clip(f.quantile(.01),f.quantile(.99)); f=f-f[held].mean(); rw=(P.loc[last]/P.loc[ent[y]]-1)
    two=pv.index[(pv[x]==1)&(pv[y]==1)].get_level_values(1).unique(); one=pv.index[(pv[x]!=1)&(pv[y]==1)].get_level_values(1).unique().difference(two)
    for n,k in(('2nd day in a row',two),('first day only',one)): out[n]+=list(f.reindex(k).dropna()); raw[n]+=list(rw.reindex(k).dropna())
for n in out: print('   %s: n=%d vs peers %+.1f%% win %.0f%% raw %+.1f'%(n,len(out[n]),np.mean(out[n])*100,(np.array(out[n])>0).mean()*100,np.mean(raw[n])*100))
