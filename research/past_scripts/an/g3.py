import io,contextlib
with contextlib.redirect_stdout(io.StringIO()):
    exec(open('g2.py').read().split('# algorithms: train')[0])
print(C[['SPY','QQQ']].loc['2026-12-01':].T.round(1).to_string())
print('stock days',list(P.index)[-9:])
HB=G['hidden buying (closes high while price falls)']; CIr=ci.rolling(5).mean(); g5=P/P.shift(5)-1; sw=rng.rolling(5).mean()
def bask(fn,H=5,mask=U,name=''):
    o=[];pk={}
    for i in range(7,len(P)-H-1):
        m=mask&P.iloc[i].notna(); b,e=P.index[i+1],P.index[i+1+H]; f=(P.loc[e]/P.loc[b]-1)[m].dropna(); s=fn(i,m).reindex(f.index).fillna(False).astype(bool); fc=f-f.groupby(cat.reindex(f.index)).transform('median')
        if s.sum()<5: continue
        o.append((b,s.sum(),f[s].mean(),f[s].median(),f.mean(),C.SPY[e]/C.SPY[b]-1,C.QQQ[e]/C.QQQ[b]-1,fc[s].mean(),(f[s]>0).mean()))
    z=pd.DataFrame(o,columns='b n r med all s q c w'.split()); k=len(z)
    print('%-46s H%d n~%3.0f starts %2d | mean %+.2f median %+.2f all %+.2f SPY %+.2f QQQ %+.2f cat %+.2f | beat both %d'%(name,H,z.n.mean(),k,*[z[c].mean()*100 for c in('r','med','all','s','q','c')],((z.r>z.s)&(z.r>z.q)).sum())); return z
def rk(X,i,m): return X.iloc[i][m].rank(pct=True)
R5=lambda i,m:rk(g5,i,m); K5=lambda i,m:rk(CIr,i,m)
two=U&(O>=2); five=U&(O>=5)
for H in(3,5):
  for nm,M in(('all',U),('2+ mgr',two),('5+ mgr',five)):
    bask(lambda i,m:rk(HB,i,m)>=.9,H,M,nm+' hidden buying top 10%')
    bask(lambda i,m:(R5(i,m)<=.3)&(K5(i,m)>=.6),H,M,nm+' fell, closes HIGH in day')
    bask(lambda i,m:(R5(i,m)<=.3)&(K5(i,m)<=.4),H,M,nm+' fell, closes LOW in day')
z=bask(lambda i,m:(R5(i,m)<=.3)&(K5(i,m)>=.6),5,two,'2+ detail'); print((z.set_index('b')*100).round(1).to_string())
i=len(P)-1
for nm,M in(('2+',two),):
    m=M&P.iloc[i].notna(); s=(R5(i,m)<=.3)&(K5(i,m)>=.6); t=pd.DataFrame({'hb':rk(HB,i,m),'g5':g5.iloc[i][m]*100,'ci':CIr.iloc[i][m],'O':O[m],'sym':raw.drop_duplicates('id',keep='last').set_index('id').symbol.reindex(HB.columns)[m]})[s].sort_values('hb',ascending=False); print(P.index[i],len(t),t.head(20).round(2).to_string(index=False))
# same idea on two years of funds
pp=lambda c:e.pivot(index='date',columns='symbol',values=c).reindex(index=C.index)[funds]
fh,fl,fc_=pp('high'),pp('low'),C[funds]; tr=(1+ret[funds].fillna(0)).cumprod().where(fc_.notna()); ft=fr.theme.reindex(funds)
FC=((fc_-fl)/(fh-fl).replace(0,np.nan)).rolling(5).mean(); F5=tr/tr.shift(5)-1; FH=FC.rank(axis=1,pct=True)-F5.rank(axis=1,pct=True)
def ft_(fn,H,name):
    o=[]
    for i in range(10,len(tr)-H-1):
        f=tr.iloc[i+1+H]/tr.iloc[i+1]-1; f=f.dropna(); s=fn(i).reindex(f.index).fillna(False); 
        if s.sum()<3: continue
        fc=f-f.groupby(ft.reindex(f.index)).transform('mean'); o.append((f[s].mean(),f.mean(),C.SPY.iloc[i+1+H]/C.SPY.iloc[i+1]-1,fc[s].mean()))
    z=np.array(o)*100; d=z[:,0]-z[:,1]; k=len(z)//2; print('FUNDS 2y %-32s H%d picks %+.2f all %+.2f SPY %+.2f vs cat %+.2f | edge yr1 %+.2f yr2 %+.2f t %.1f'%(name,H,z[:,0].mean(),z[:,1].mean(),z[:,2].mean(),z[:,3].mean(),d[:k].mean(),d[k:].mean(),d.mean()/d.std()*(len(d)/H)**.5))
a_=F5.rank(axis=1,pct=True);b_=FC.rank(axis=1,pct=True)
for H in(3,5,10):
    ft_(lambda i:FH.iloc[i].rank(pct=True)>=.9,H,'hidden buying top 10%'); ft_(lambda i:(a_.iloc[i]<=.3)&(b_.iloc[i]>=.6),H,'fell, closes HIGH'); ft_(lambda i:(a_.iloc[i]<=.3)&(b_.iloc[i]<=.4),H,'fell, closes LOW')
