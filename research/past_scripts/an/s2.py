exec(open('s1.py').read().split("print('MANAGER MOVES")[0])
st=pd.concat([pd.read_csv(f) for f in glob.glob(R+'data/market/stocks/*.csv')]); st=st[st.currency=='USD']; st['dv']=st.close*st.volume
dv=st.groupby('id').dv.median().reindex(P.columns); ow=own['2026-12-15'].reindex(P.columns).fillna(0)
AI={'AI and software','Semiconductors and memory','Components and optics','Cloud and data centers','Robotics and physical AI','Quantum','Cybersecurity','Broad tech','Connectivity','China and Asia tech'}
isai=th.isin(AI); vol=P.pct_change(fill_method=None).std()
def rolltest(n,mask,L=5,H_=5,frac=.2,idx=None):
    cols=P.columns[mask.values]; r=[];w=[];l=[];both=[]
    for i in range(L,len(days)-H_-1):
        if idx and not idx[0]<=i<idx[1]: continue
        s=peer(days[i-L],days[i]).reindex(cols); f=peer(days[i+1],days[i+1+H_]).reindex(cols); x=pd.concat([s,f],axis=1).dropna(); x.columns=['s','f']
        if len(x)<25: continue
        q=x.s.rank(pct=True); l.append(x.f[q<=frac].mean()-x.f.mean()); w.append(x.f[q>1-frac].mean()-x.f.mean())
    if not l: print(n,'none');return
    l,w=np.array(l),np.array(w); print('  %-44s n=%4d stocks | fell most: %+.2f%% (ahead %2.0f%% of %d start days) | ran most: %+.2f%% (behind %2.0f%%)'%(n,mask.sum(),l.mean()*100,(l>0).mean()*100,len(l),w.mean()*100,(w<0).mean()*100))
A=pd.Series(True,index=P.columns); v=vol.rank(pct=True)
for L,H_ in((5,5),(3,3),(5,3)):
    print('past',L,'next',H_)
    rolltest('all',A,L,H_); rolltest('biggest 500 by trading',dv.rank(ascending=False)<=500,L,H_); rolltest('AI and tech categories',isai,L,H_); rolltest('NOT AI or tech',~isai,L,H_); rolltest('calm half',v<.5,L,H_); rolltest('jumpy half',v>=.5,L,H_); rolltest('5+ manager companies own it',ow>=5,L,H_); rolltest('2-4 manager companies',(ow>=2)&(ow<5),L,H_); rolltest('no manager owns it',ow==0,L,H_)
    n=len(days); rolltest('all, first half of starts',A,L,H_,idx=(0,(L+n-H_-1)//2)); rolltest('all, second half',A,L,H_,idx=((L+n-H_-1)//2,99))
# do manager buys add beyond price move? match each bought stock w/ peers of similar prior 5d
print('MANAGER BUYS matched to stocks with the same recent 5-day move (buy next close, to Dec 23)')
for lab,cond in(('bought/added >5%',lambda k:k.act&(k.chg>.05)),('cut >5%',lambda k:k.act&(k.chg<-.05)),('rule funds bought',lambda k:~k.act&(k.chg>.05))):
    raw=[];adj=[];pre=[]
    for d,k in E.dropna(subset=['known']).groupby('d'):
        b=k.known.iloc[0]; i=days.index(d); s=peer(days[i-5],d); f=peer(b,last); x=pd.concat([s,f],axis=1).dropna(); x.columns=['s','f']; bins=pd.qcut(x.s,20,labels=False); ids=k[cond(k)].security_id.unique(); un=x.f.groupby(bins).transform('mean')
        j=[t for t in ids if t in x.index]; raw.append(x.f.reindex(j)-x.f.mean()); adj.append((x.f-un).reindex(j)); pre.append(x.s.reindex(j))
    line(lab+' raw',pd.concat(raw).groupby(level=0).mean()); line(lab+' after matching recent move',pd.concat(adj).groupby(level=0).mean()); print('      had already moved vs peers: %+.1f%%'%(pd.concat(pre).mean()*100))
# buys on dips vs on runs
o={'dip':[],'run':[]}
for d,k in E.dropna(subset=['known']).groupby('d'):
    b=k.known.iloc[0]; i=days.index(d); s=peer(days[i-5],d); f=peer(b,last); f=f-f.mean(); ids=pd.Index(k[k.act&(k.chg>.05)].security_id.unique()); o['dip'].append(f.reindex([t for t in ids if s.get(t,np.nan)<0])); o['run'].append(f.reindex([t for t in ids if s.get(t,np.nan)>0]))
line('managers bought after it lagged peers',pd.concat(o['dip']).groupby(level=0).mean()); line('managers bought after it beat peers',pd.concat(o['run']).groupby(level=0).mean())
# now
s=peer(days[-6],days[-1]); r=(P.iloc[-1]/P.iloc[-6]-1); on=own['2026-12-23'].reindex(P.columns).fillna(0); t=pd.DataFrame({'t':nm.reindex(P.columns),'th':th,'vs':(s*100).round(1),'r':(r*100).round(1),'own':on,'pct':s.rank(pct=True).round(2)}).dropna()
b=E[E.act&(E.chg>.05)&(E.d>='2026-12-17')].groupby('security_id').co.nunique(); se=E[E.act&(E.chg<-.05)&(E.d>='2026-12-17')].groupby('security_id').co.nunique(); t['buy']=b.reindex(t.index).fillna(0);t['sell']=se.reindex(t.index).fillna(0)
print('lagging, 5+ managers'); print(t[t.own>=5].sort_values('vs').head(14).to_string(index=False)); print('ran, 5+ managers'); print(t[t.own>=5].sort_values('vs').tail(12).to_string(index=False)); print(t[t.t.isin(['ANT','ALAB','LITE','MRVL'])].to_string(index=False))
