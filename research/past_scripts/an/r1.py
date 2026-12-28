import io,contextlib
with contextlib.redirect_stdout(io.StringIO()):
    exec(open('s2.py').read().split('A=pd.Series(True')[0])
ids=P.columns; d0='2026-12-15'; SW={'LYTE','CCML','XWNG','DRAM','SMRZ','ROBX','XQBT','LLMA','CPU','NCLD','AHBM','HUMN','QC','MLCC'}
a=h[(h.d==d0)&h.act]; O=a.groupby('security_id').co.nunique().reindex(ids).fillna(0); held=pd.Series(ids.isin(h[h.d==d0].security_id.unique()),index=ids)
W=a.pivot_table(index='security_id',columns='fund',values='weight_pct',aggfunc='sum').reindex(ids).fillna(0); W=W.loc[:,W.sum()>20]
# best ideas: overweight vs the average of the other manager funds in the same fund theme (or all, if few)
ft=fr.theme.reindex(W.columns); T={}
for f in W: 
    g=[x for x in W if x!=f and ft[x]==ft[f]]; g=g if len(g)>=3 else [x for x in W if x!=f]; T[f]=W[f]-W[g].mean(axis=1)
T=pd.DataFrame(T); so=pd.read_csv(R+'data/fund_stats.csv'); so=so[so.as_of.between('2026-12-14','2026-12-23')]; tna=h[h.d==d0].groupby('fund').market_value_usd.sum().reindex(W.columns)
best1=pd.Series(False,index=ids); best3=best1.copy(); bs=best1.copy()
for f in T:
    top=T[f].nlargest(3).index; best1[top[0]]=True; best3[top]=True
    if tna[f]<250e6: bs[top]=True
liq=dv.rank(ascending=False)<=500
# connected return: for each stock, mean peer-relative return of the stocks that share its manager funds
B=(W>0).astype(float); B=B.loc[:,B.sum()<=150]; own_=B.sum(axis=1); S_=B.values@np.diag(1/np.maximum(B.sum().values,1))@B.values.T; np.fill_diagonal(S_,0); S_=S_/np.maximum(S_.sum(1,keepdims=True),1e-9)
vfile=st.pivot_table(index='date',columns='id',values='dv',aggfunc='last').reindex(columns=ids)
def sig(i,L=5):
    s=peer(days[i-L],days[i]).reindex(ids); q=s[held].rank(pct=True).reindex(ids); con=pd.Series(S_@s.fillna(0).values,index=ids).where(own_>0); qc=con[held].rank(pct=True).reindex(ids)
    cat=(P.loc[days[i]]/P.loc[days[i-L]]-1).groupby(th).median(); cr=th.map(cat); cq=cr.rank(pct=True)
    v5=vfile.reindex(days[i-L+1:i+1]).max()/vfile.median(); 
    return s,q,con,qc,cr,cq,v5
def run(name,fn,H_=5,split=True):
    o=[]
    for i in range(5,len(days)-H_-1):
        m=fn(*sig(i)).fillna(False).astype(bool)&held; b,e=days[i+1],days[i+1+H_]; f=peer(b,e).reindex(ids); f=f.clip(f.quantile(.01),f.quantile(.99)); f=f-f[held].mean(); x=f[m].dropna()
        if len(x)<4: continue
        o.append((b,x.mean(),(P.loc[e]/P.loc[b]-1)[x.index].mean(),C.SPY[e]/C.SPY[b]-1,C.QQQ[e]/C.QQQ[b]-1,len(x)))
    z=pd.DataFrame(o,columns='b p r s q n'.split())
    if len(z)<4: print('%-52s too few'%name); return
    bo=((z.r>z.s)&(z.r>z.q)); k=len(z)//2
    print('%-52s H%d n~%3d | vs peers %+.1f (ahead %d/%d; 1st half %+.1f 2nd %+.1f) | raw %+.1f SPY %+.1f QQQ %+.1f both %d/%d'%(name,H_,z.n.mean(),z.p.mean()*100,(z.p>0).sum(),len(z),z.p[:k].mean()*100,z.p[k:].mean()*100,z.r.mean()*100,z.s.mean()*100,z.q.mean()*100,bo.sum(),len(z)))
for H_ in(3,5):
    run('BASE snap-back, 5+ managers',lambda s,q,c,qc,cr,cq,v:(q<=.2)&(O>=5),H_)
    run('best ideas (each fund top 3 overweight)',lambda s,q,c,qc,cr,cq,v:best3,H_); run('best idea #1 only',lambda s,q,c,qc,cr,cq,v:best1,H_); run('best ideas of small funds',lambda s,q,c,qc,cr,cq,v:bs,H_)
    run('best ideas + lagged',lambda s,q,c,qc,cr,cq,v:best3&(q<=.3),H_); run('best ideas + ran',lambda s,q,c,qc,cr,cq,v:best3&(q>=.7),H_)
    run('lagged AND its connected stocks lagged',lambda s,q,c,qc,cr,cq,v:(q<=.25)&(qc<=.25)&(O>=2),H_); run('lagged but connected stocks did fine',lambda s,q,c,qc,cr,cq,v:(q<=.25)&(qc>=.6)&(O>=2),H_)
    run('connected stocks ran, it has not',lambda s,q,c,qc,cr,cq,v:(q.between(.2,.6))&(qc>=.85)&(O>=2),H_)
    run('lagged quietly (no volume spike)',lambda s,q,c,qc,cr,cq,v:(q<=.2)&(v<1.5)&(O>=2),H_); run('lagged on a volume spike (news)',lambda s,q,c,qc,cr,cq,v:(q<=.2)&(v>=2)&(O>=2),H_)
    run('hot category, stock lagging',lambda s,q,c,qc,cr,cq,v:(q<=.3)&(cq>=.7)&(O>=2),H_); run('cold category, stock lagging',lambda s,q,c,qc,cr,cq,v:(q<=.3)&(cq<=.3)&(O>=2),H_)
    def vote(s,q,c,qc,cr,cq,v):
        sc=(1-q)+(O.rank(pct=True))+(T.max(axis=1).rank(pct=True))+(dv.rank(pct=True))+(1-(v.rank(pct=True))*0.5)
        return sc[held].rank(ascending=False).reindex(ids)<=25
    run('team vote: 5 weak signals, top 25',vote,H_)
# forced selling: funds with money leaving vs coming
SO=so.pivot_table(index='fund',columns='as_of',values='shares_outstanding',aggfunc='last')
act=[f for f in h.fund.unique() if f in SO.index]; print('FORCED FLOW')
for a_,b_ in(('2026-12-15','2026-12-18'),('2026-12-16','2026-12-21')):
    fl=(SO[b_]/SO[a_]-1).dropna(); x=h[(h.d==a_)&h.fund.isin(fl.index)].copy(); x['f$']=x.market_value_usd*x.fund.map(fl); p=(x.groupby('security_id')['f$'].sum().reindex(ids)/dv).dropna(); p=p[held.reindex(p.index)]; bb=days[days.index(b_)+1]; f=peer(bb,last); f=f-f.reindex(p.index).mean(); q=p.rank(pct=True)
    same=peer(a_,b_); print(' ',b_,'pushed up hardest (top 10%%): during %+.1f after %+.1f | sold hardest: during %+.1f after %+.1f'%(same.reindex(p.index[q>.9]).mean()*100,f.reindex(p.index[q>.9]).mean()*100,same.reindex(p.index[q<.1]).mean()*100,f.reindex(p.index[q<.1]).mean()*100),'biggest sold',[nm[i] for i in p.nsmallest(6).index],'share of a day trading',round(p.min(),2),round(p.max(),2))
i=len(days)-1; s,q,c,qc,cr,cq,v=sig(i)
print('NOW best ideas+lagged',[nm[k] for k in ids[(best3&(q<=.3)&held).fillna(False)]][:20]); print('NOW lag+connected lag',[nm[k] for k in ids[((q<=.25)&(qc<=.25)&(O>=2)).fillna(False)]][:25])
