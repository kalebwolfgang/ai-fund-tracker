from load import *
import os,warnings,re; warnings.filterwarnings('ignore')
L=[]
for f in fr.index:
    for n in sorted(os.listdir(R+'data/holdings/'+f)):
        x=pd.read_csv(R+f'data/holdings/{f}/{n}',dtype={'cusip':str,'ticker':str},usecols=['fund','as_of','collected_at','line_type','security_id','ticker','name','shares','market_value_usd','weight_pct','price_usd','restricted']); x['d']=n[:10]; L.append(x[(x.line_type=='stock')&(x.restricted!='yes')])
h=pd.concat(L); h['co']=h.fund.map(fr.company); h['act']=h.fund.map(fr['style']).eq('active'); h['theme']=h.fund.map(fr.theme)
h=h[h.shares>0]
px=h[h.price_usd>0].groupby(['d','security_id']).price_usd.median().unstack()
st=pd.concat([pd.read_csv(f) for f in glob.glob(R+'data/market/stocks/*.csv')]); us=st[st.currency=='USD']; yh=us.pivot_table(index='date',columns='id',values='close',aggfunc='last')
P=yh.combine_first(px); usid=set(us.id); P=P[[c for c in P if c in usid]]; P=P[P.index.isin(C.index)]
print('price cols',P.shape,P.notna().sum(axis=1).tail(8).to_dict())
nm=h.groupby('security_id').ticker.agg(lambda s:s.dropna().mode().iloc[0] if len(s.dropna()) else '?')
days=['2026-12-15','2026-12-16','2026-12-17','2026-12-18','2026-12-21','2026-12-22','2026-12-23']
S=h.groupby(['fund','security_id','d']).shares.sum().unstack().reindex(columns=days); W=h.groupby(['fund','security_id','d']).weight_pct.sum().unstack().reindex(columns=days)
have=h.groupby(['fund','d']).size().unstack().reindex(columns=days).notna()
S=S.fillna(0).where(have.reindex(S.index.get_level_values(0)).values)
# flow factor: median share ratio per fund-day
ev_=[]
for a,b in zip(days,days[1:]):
    r=(S[b]/S[a]).where((S[a]>0)&(S[b]>0)); m=r.groupby(level=0).median()
    k=S.index.get_level_values(0).map(m); chg=pd.Series(np.where(S[a]>0,S[b]/(S[a]*k)-1,np.where(S[b]>0,9,np.nan)),index=S.index)
    chg[S[a].isna()|S[b].isna()]=np.nan
    z=pd.DataFrame({'chg':chg,'w':W[b],'d':b}).reset_index(); ev_.append(z)
E=pd.concat(ev_).dropna(subset=['chg']); E['act']=E.fund.map(fr['style']).eq('active'); E['co']=E.fund.map(fr.company)
E['buy']=E.chg>.05; E['sell']=E.chg<-.05
q=C['QQQ']
def fwd(ids,a,b='2026-12-23'):
    x=(P.loc[b]/P.loc[a]-1).reindex(ids).dropna(); return x
def rep(label,ids,a,b='2026-12-23',uni=None):
    x=fwd(ids,a,b); u=fwd(uni,a,b) if uni is not None else None
    print('  %-46s n=%3d avg %+.1f%% med %+.1f%% beat QQQ %.0f%% | QQQ %+.1f%% SPY %+.1f%% all held %s'%(label,len(x),x.mean()*100,x.median()*100,(x>q[b]/q[a]-1).mean()*100,(q[b]/q[a]-1)*100,(C.SPY[b]/C.SPY[a]-1)*100,'' if u is None else '%+.1f%%'%(u.mean()*100)))
allh=S.index.get_level_values(1).unique()
print('A. owned by how many companies managers (Dec 15 files, bought Dec 16 close)')
own=h[(h.d=='2026-12-15')&h.act].groupby('security_id').co.nunique()
for a in('2026-12-16','2026-12-18'):
    for lo,hi in((1,1),(2,3),(4,6),(7,9),(10,20)): rep(f'{a[5:]}: {lo}-{hi} manager companies',own[(own>=lo)&(own<=hi)].index,a,uni=allh)
print('B. bought by managers up to Dec 18/21/22, entry after known')
for upto,entry in(('2026-12-17','2026-12-18'),('2026-12-18','2026-12-21'),('2026-12-21','2026-12-22')):
    e=E[E.act&(E.d<=upto)&(E.d>'2026-12-15')]; b=e[e.buy].groupby('security_id').co.nunique(); s_=e[e.sell].groupby('security_id').co.nunique(); net=b.sub(s_,fill_value=0)
    for l,i in(('1 company net buying',net[net==1].index),('2+ net buying',net[net>=2].index),('3+ net buying',net[net>=3].index),('1+ net selling',net[net<=-1].index),('2+ net selling',net[net<=-2].index)): rep(entry[5:]+' '+l,i,entry,uni=allh)
print('C. index reshuffle Dec 18: forced buying/selling')
e=E[~E.act&(E.d=='2026-12-18')]; c=e.groupby('security_id').agg(b=('buy','sum'),s=('sell','sum')); net=c.b-c.s
for a,b in(('2026-12-15','2026-12-17'),('2026-12-15','2026-12-18'),('2026-12-18','2026-12-21'),('2026-12-18','2026-12-23'),('2026-12-21','2026-12-23')):
    print(a,b); rep('3+ rule funds bought',net[net>=3].index,a,b,allh); rep('3+ rule funds sold',net[net<=-3].index,a,b,allh)
print('D. dips vs rips'); 
e=E[E.act&E.buy&(E.d<='2026-12-21')]; 
r5=[]
for _,x in e.iterrows():
    i=list(P.index).index(x.d)
    if x.security_id in P: r5.append((x.security_id,x.d,P[x.security_id].iloc[i]/P[x.security_id].iloc[i-5]-1,x.chg,x.w,x.fund))
r5=pd.DataFrame(r5,columns=['id','d','r5','chg','w','fund']); r5['f']=[ (P.loc['2026-12-23',i]/P[i].iloc[list(P.index).index(d)+1]-1)-(q['2026-12-23']/q.iloc[list(q.index).index(d)+1]-1) for i,d in zip(r5.id,r5.d)]
r5=r5.dropna(); r5=r5.groupby(['id']).agg(d=('d','first'),r5=('r5','first'),chg=('chg','max'),w=('w','max'),f=('f','first'),n=('fund','nunique'))
print('  after a drop',r5[r5.r5<0].f.agg(['mean','median','count']).round(4).to_dict(),'after rise >10%',r5[r5.r5>.1].f.agg(['mean','median','count']).round(4).to_dict()); print('  new',r5[r5.chg>5].f.agg(['mean','count']).round(4).to_dict(),'add',r5[r5.chg<5].f.agg(['mean','count']).round(4).to_dict(),'big>1%',r5[r5.w>1].f.agg(['mean','median','count']).round(4).to_dict(),'small<.3%',r5[r5.w<.3].f.agg(['mean','median','count']).round(4).to_dict())
print('E. each manager fund vs own-theme: funds return Dec15-23'); 
gr=(1+ret.fillna(0)).cumprod(); w=(gr.loc['2026-12-23']/gr.loc['2026-12-15']-1)
z=pd.DataFrame({'r':w.reindex(fr.index),'s':fr['style'].fillna('rules'),'t':fr.theme}); print((z.groupby('s').r.agg(['mean','median','count'])*1).round(3)); print('SPY %.3f QQQ %.3f'%(w.SPY,w.QQQ)); print(z.groupby('t').r.agg(['median','count']).round(3).sort_values('median').tail(5))
print('strongest consensus buys through 12-23'); e=E[E.act&(E.d>'2026-12-16')]; b=e[e.buy].groupby('security_id').co.nunique(); s_=e[e.sell].groupby('security_id').co.nunique(); net=b.sub(s_,fill_value=0).sort_values(ascending=False)
print([(nm[i],int(v)) for i,v in net.head(22).items()]); print([(nm[i],int(v)) for i,v in net.tail(14).items()])
h.to_pickle('h.pkl'); E.to_pickle('E.pkl'); P.to_pickle('P.pkl')
