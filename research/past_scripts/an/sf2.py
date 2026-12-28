import pandas as pd,numpy as np,pickle
D='/home/claude/ai-fund-tracker/data/sec_funds/'; rd=lambda n:pd.read_csv(D+n+'.csv.xz',keep_default_na=False,na_values=[''])
A,st=pickle.load(open('/tmp/A.pkl','rb')); mv=pickle.load(open('/tmp/mv.pkl','rb')); M=list(A.index); spy=A['78462F103']
Af=A.ffill(limit=3); last=A.apply(lambda s:s.last_valid_index())
etf=st.name.fillna('').str.contains(r'ETF|SPDR|iShares|Vanguard|ProShares|Index Fund|Select Sector|WisdomTree|Direxion|VanEck|Invesco QQQ|Global X|Trust Series|Fund',case=False,regex=True)
def grid(kind,c): return mv[mv.kind==kind].pivot(index='mon',columns='k',values=c).reindex(M).reindex(columns=A.columns)
R3=lambda X:X.fillna(0).rolling(3,min_periods=3).sum()
G={kd:{c:R3(grid(kd,c)) for c in('holders','n_new','n_up','n_down','n_out','pts')} for kd in('active','index','topic')}
tot=sum(G[k]['holders'] for k in G); ok=(tot>=30)&(A>=5)&(~etf.reindex(A.columns).fillna(False).values)&A.notna(); ok=ok&(G['active']['holders']>=10)
pastret={k:Af/Af.shift(k)-1 for k in(1,3,6,12)}
def fwd(H):  # known by the end of month t, bought at the end of month t; a stock that vanishes is kept at its last price
    X=A.ffill(); f=X.shift(-H)/X-1; f.iloc[-H:]=np.nan; return f
def port(mask,H,w=None):
    f=fwd(H); u=f.where(ok); base=u.mean(axis=1); s=(f.where(mask&ok)).mean(axis=1); n=(mask&ok&f.notna()).sum(axis=1); e=(s-base)[n>=5].dropna(); sp_=(spy.shift(-H)/spy-1).reindex(e.index); return e,s.reindex(e.index)-sp_,n.reindex(e.index).mean()
def show(lab,mask):
    o=[lab]; h=[np.nan]*4
    for H in(1,3,6):
        e,x,n=port(mask,H); 
        if len(e)<12: o+=[np.nan]*4; continue
        o+=[round(e.mean()*100/H,2),round(e.mean()/e.std()*np.sqrt(len(e)/H),1)]
        if H==3: h=[round(e[(e.index<'2023')].mean()*100/H,2),round(e[(e.index>='2023')].mean()*100/H,2),round(x.mean()*100/H,2),int(n)]
    return o+h
a=G['active']; t=G['topic']; ix=G['index']; act=(a['n_new']+a['n_up']-a['n_down']-a['n_out'])/a['holders'].clip(lower=5); new=a['n_new']/a['holders'].clip(lower=5); net=(a['n_new']-a['n_out'])/a['holders'].clip(lower=5); pts=a['pts']/a['holders'].clip(lower=5); tp=(t['n_new']+t['n_up']-t['n_down']-t['n_out'])/t['holders'].clip(lower=3)
grow=a['holders']/a['holders'].shift(3)-1; ihold=ix['holders']/ix['holders'].shift(3)-1
rk=lambda X:X.where(ok).rank(axis=1,pct=True)
if __name__=='__main__':
    print('stocks a month',ok.sum(axis=1).iloc[::12].to_dict()); ra,rn,rnet,rp,rg,rt=map(rk,(act,new,net,pts,grow,tp)); p3=rk(pastret[3]); p6=rk(pastret[6]); p12=rk(pastret[12]); flat=(pastret[3].sub(fwd(1)*0+pastret[3].where(ok).median(axis=1).values[:,None])).abs()<.05
    acc=(act>0)&(act>act.shift(3))&(act.shift(3)>act.shift(6))
    S={'most buying by count (top 10%)':ra>.9,'most selling by count (bottom 10%)':ra<.1,'most NEW buyers (top 10%)':rn>.9,'most new minus sold out (top 10%)':rnet>.9,'most sold out (bottom 10%)':rnet<.1,'biggest size added (top 10%)':rp>.9,'biggest size cut (bottom 10%)':rp<.1,'more funds own it than 3mo ago (top 10%)':rg>.9,'fewer funds own it (bottom 10%)':rg<.1,'topic funds buying (top 10%)':rt>.9,'topic funds selling (bottom 10%)':rt<.1,
     'buying speeding up 3 quarters in a row':acc,'top 20% buying two quarters running':(ra>.8)&(ra.shift(3)>.8),'RKLB type: heavy buying, price just fine':(ra>.9)&flat,'heavy buying, price fell':(ra>.9)&(p3<.3),'heavy buying, price hot':(ra>.9)&(p3>.8),'heavy selling, price hot':(ra<.1)&(p3>.8),'managers and topic funds both buying':(ra>.8)&(rt>.8),'managers buying, index funds not':(ra>.9)&(rk(ihold)<.5),'managers buying + 12mo leader':(ra>.8)&(p12>.8),'12mo leader, managers not buying':(ra<.4)&(p12>.8),'few owners, lots of new buyers':(rn>.9)&(rk(a['holders'])<.3),'well owned, lots of new buyers':(rn>.9)&(rk(a['holders'])>.6)}
    print(pd.DataFrame([show(k,v) for k,v in S.items()],columns='signal 1mo t1 3mo t3 6mo t6 to22 from23 vsSPY n'.split()).to_string(index=False))
