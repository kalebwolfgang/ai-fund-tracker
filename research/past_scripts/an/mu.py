import pandas as pd,numpy as np,glob,os,json,pickle
os.chdir('/home/claude/ai-fund-tracker'); L=[]
for f in glob.glob('data/holdings/*/*.csv'):
    d=pd.read_csv(f,dtype=str); d['date']=os.path.basename(f)[:10]; L.append(d[d.line_type=='stock'])
H=pd.concat(L); H['shares']=pd.to_numeric(H.shares,errors='coerce'); H['w']=pd.to_numeric(H.weight_pct,errors='coerce'); H['v']=pd.to_numeric(H.market_value_usd,errors='coerce'); fr=pd.read_csv('funds.csv').set_index('ticker')
mu=H[H.ticker.fillna('').str.match(r'^MU( |$)')&H.name.str.contains('MICRON',case=False)]; print(mu.security_id.value_counts().to_dict()); ID=mu.security_id.mode()[0]
S=pd.read_csv('data/fund_stats.csv',low_memory=False); so=S[S.as_of>='2026-12-10'].pivot_table(index='fund',columns='as_of',values='shares_outstanding',aggfunc='last')
PX=pd.read_csv('data/market/history/us_stocks_2y.csv.xz'); p=PX[PX.symbol=='MU'].set_index('date').close; print('price',p.loc['2026-12-10':].round(1).to_dict()); print('gains 1mo 3mo 1yr',[round((p.iloc[-1]/p.iloc[-1-k]-1)*100) for k in(21,63,250)],'from high %.0f%%'%((p.iloc[-1]/p.max()-1)*100),p.idxmax()); pxl=p.iloc[-1]
o=[]
for f,d in H.groupby('fund'):
    ds=sorted(x for x in d.date.unique() if '2026-12-15'<=x<='2026-12-24'); 
    if len(ds)<2: continue
    a,b=d[d.date==ds[0]].groupby('security_id').shares.sum(),d[d.date==ds[-1]].groupby('security_id').shares.sum(); m0,m1=a.get(ID,0),b.get(ID,0)
    if not m0 and not m1: continue
    c=(b/a).dropna(); med=c.median() if len(c)>=5 else 1; g=so.loc[f].dropna() if f in so.index else []; q=g.iloc[-1]/g.iloc[0]-1 if len(g)>1 else np.nan
    o.append((f,fr.company[f],fr['style'][f]=='active',fr.theme[f],ds[0][-2:],ds[-1][-2:],m0,m1,m1-m0,m0*(med-1),m1-m0*med,(m1/(m0*med)-1)*100 if m0 else np.nan,med*100-100,q*100,d[(d.date==ds[-1])&(d.security_id==ID)].w.sum()))
D=pd.DataFrame(o,columns='fund co act theme d0 d1 m0 m1 chg money chose chose% allmoved% flow% w'.split()); D['usd']=D.chose*pxl/1e6
print(len(D),'funds',D.co.nunique(),'companies'); print('totals $M',{k:round(D[k].sum()*pxl/1e6,1) for k in('m0','m1','chg','money','chose')}); print('active $M',{k:round(D[D.act][k].sum()*pxl/1e6,1) for k in('m0','chg','money','chose')})
print(D.reindex(D.chg.abs().sort_values(ascending=False).index).head(22).round(1).to_string()); A=D[D.act]; print('active choosers up>5%',A[(A['chose%']>5)|(A.m0==0)][['fund','co','chose%','usd','w']].round(1).values.tolist(),'\ndown',A[(A['chose%']<-5)][['fund','co','chose%','usd','w']].round(1).values.tolist())
c=json.load(open('docs/data/combos.json')); print([(t['combo'],t['date'],t['status']) for t in c['trades'] if t.get('id')==ID]); print([x for x in c['points'] if x.get('id')==ID])
mv=pickle.load(open('/tmp/mv.pkl','rb')); AA,st=pickle.load(open('/tmp/A.pkl','rb')); k='595112103'; allm=sorted(mv.mon.unique()); G=lambda kd:mv[(mv.k==k)&(mv.kind==kd)].set_index('mon').reindex(allm)[['holders','weight','n_new','n_up','n_down','n_out','pts']].fillna(0).rolling(3).sum().iloc[2::3].tail(9)
print(st.name.get(k)); print(G('active').assign(avgw=lambda d:d.weight/d.holders).round(2).to_string()); print(G('index').tail(4).round(1).to_string())
t=mv[mv.mon.isin(allm[-3:])]; m=t[t.kind=='active'].groupby('k')[['holders','n_new','n_out','n_up','n_down']].sum(); m=m[m.holders>=10]; w=m[m.holders.rank(pct=True)>.6]; s=w.n_new/w.holders; print('new owner rank',round(s.rank(pct=True)[k],3),round(s[k],3)); print('MU month price',AA[k].dropna().iloc[-14:].round(0).to_dict())
