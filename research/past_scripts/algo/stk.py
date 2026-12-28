# single stocks: big days with and without headlines, dips, breakouts, inside strong and weak groups
import pickle,numpy as np,pandas as pd,warnings; warnings.filterwarnings('ignore')
cal,sy,C,H,V,R=pickle.load(open('px.pkl','rb')); ok=pickle.load(open('match.pkl','rb')); si={s:i for i,s in enumerate(sy)}; n=len(cal)
px,L,spy_,O,MV=pickle.load(open('/home/claude/own/o.pkl','rb')); own=O['theme']; Z=pickle.load(open('/home/claude/news/agg.pkl','rb')); canon=Z['canon']; ei={e:i for i,e in enumerate(Z['ents'])}
ks=[k for k in ok if ok[k] in si]; best={}
for k in ks: best.setdefault(ok[k],[]).append(k)
S=sorted(best); ix=np.array([si[s] for s in S]); m=len(S); r=np.nan_to_num(R[:,ix]).astype(np.float64); r=np.clip(r,-.9,1.5); sp=np.nan_to_num(R[:,si['SPY']]).astype(float); c=C[:,ix].astype(float); v=V[:,ix].astype(float)
mo=[pd.Period(x[:7],'M') for x in cal]; ow=np.zeros((n,m),bool); O2=(own>=1); cols={k:i for i,k in enumerate(own.columns)}; OV_=O2.values
for t in range(n):
    p=mo[t]-2
    if p<own.index[2]: continue
    row=OV_[min(p.ordinal-own.index[0].ordinal,len(own)-1)]
    if t==0 or mo[t]!=mo[t-1] or not ow[t-1].any(): cur=np.array([any(row[cols[k]] for k in best[s]) for s in S])
    ow[t]=cur
dv=pd.DataFrame(np.nan_to_num(c*v)); adv=dv.rolling(60,min_periods=40).median().shift(1).values; U=ow&(np.nan_to_num(c)>5)&(adv>5e6)&np.isfinite(c)
lr=np.log1p(r); ls=np.log1p(sp); cl=np.cumsum(lr,0); cs=np.cumsum(ls); rel=lr-ls[:,None]; crel=np.cumsum(rel,0)
back=lambda x,k:np.concatenate([np.full((k,)+x.shape[1:],np.nan),x[:-k]]); bk=lambda k:crel-back(crel,k)
sd=pd.DataFrame(rel).rolling(63,min_periods=50).std().shift(1).values; zday=rel/sd; volx=(c*v)/adv
# news: headlines on the day (calendar days since last close through this close's date), and usual
nd=np.load('nd.npy'); days=Z['days']; cd=np.searchsorted(pd.DatetimeIndex(cal).values,days.values,side='left')  # story on a weekend counts for the next session
e2=np.full(len(ei),-1); 
for j,s in enumerate(S):
    for k in best[s]:
        if 'K:'+k in canon: e2[ei[canon['K:'+k]]]=j
q=e2[nd[:,1]]; tt=cd[nd[:,0]]; g=(q>=0)&(tt<n); HN=np.zeros((n,m),np.float32); DN=HN.copy(); np.add.at(HN,(tt[g],q[g]),nd[g,3]); np.add.at(DN,(tt[g],q[g]),nd[g,4])
hs=pd.DataFrame(HN); h2=hs.rolling(2,min_periods=1).sum().values; h60=hs.rolling(120,min_periods=60).mean().shift(3).values; d2_=pd.DataFrame(DN).rolling(2,min_periods=1).sum().values
if __name__=='__main__':
    print(m,'stocks; in the universe a day',U[600::200].sum(1))
    lo,hi=[next(i for i in range(n) if cal[i]>=d) for d in('2020-03-01','2023-12-29')]
    def F(h): x=np.full_like(crel,np.nan); x[:-h-1]=crel[h+1:]-crel[1:-h]; return x
    FW={h:F(h) for h in(1,5,10,21,63)}; 
    def ev(lab,mask,a=lo,b=hi,pr=True):
        mk=mask&U; mk[:a]=False; mk[b:]=False; o=f'{lab:58s} n{mk.sum():7d}'; res=[]
        for h in(5,21,63):
            x=np.where(mk,FW[h],np.nan); al=np.where(U,FW[h],np.nan); d=np.nanmean(x,1)-np.nanmean(al,1); d[b-h-1:]=np.nan; d=d[np.isfinite(d)]; 
            w=pd.Series(d).rolling(max(1,h)).mean().iloc[::max(1,h)].dropna(); t_=w.mean()/w.std()*np.sqrt(len(w)) if len(w)>8 else np.nan; o+=f' | {h}d {d.mean()*100:+5.2f} t{t_:4.1f}'; res+=[d.mean()*100,t_]
        if pr: print(o)
        return res
    news=(h2>=1); big=(h2>=3)&(h2>4*np.nan_to_num(h60)); no=(h2==0)&(d2_==0)
    print('\nEVENTS 2020-2023, difference from the average fund-owned stock')
    up=(zday>3)&(rel>.04); dn=(zday<-3)&(rel<-.04); vb=volx>2.5; hi1=cl>=pd.DataFrame(cl).rolling(252,min_periods=200).max().values-.001
    for lab,q_ in {'big up day':up,'big up day, headline':up&news,'big up day, headline burst':up&big,'big up day, no news':up&no,'big up day + heavy volume + headline':up&vb&news,'big up day + heavy volume, no news':up&vb&no,'big down day':dn,'big down day, headline':dn&news,'big down day, headline burst':dn&big,'big down day, no news':dn&no,'big down + heavy volume + headline':dn&vb&news,'new 1yr high':hi1,'new 1yr high + heavy volume':hi1&vb,'new 1yr high + headline':hi1&news,'new 1yr high, no news':hi1&no}.items(): ev(lab,q_)
    b5,b21,b126=bk(5),bk(21),bk(126); m200=pd.DataFrame(cl).rolling(200,min_periods=150).mean().values; r5=pd.DataFrame(np.where(U,b5,np.nan)).rank(axis=1,pct=True).values; r21=pd.DataFrame(np.where(U,b21,np.nan)).rank(axis=1,pct=True).values; r126=pd.DataFrame(np.where(U,b126,np.nan)).rank(axis=1,pct=True).values
    n5=hs.rolling(5,min_periods=1).sum().values; print()
    for lab,q_ in {'worst tenth of the week':r5<.1,'worst tenth of the week, no headlines':(r5<.1)&(n5==0),'worst tenth of the week, headlines':(r5<.1)&(n5>0),'best tenth of the week':r5>.9,'best tenth of the week, headlines':(r5>.9)&(n5>0),'best tenth, no headlines':(r5>.9)&(n5==0),'6mo winner':r126>.8,'6mo winner in a weekly dip':(r126>.8)&(r5<.2),'6mo winner in a dip, no headlines':(r126>.8)&(r5<.2)&(n5==0),'6mo winner in a dip, headlines':(r126>.8)&(r5<.2)&(n5>0),'6mo winner + big up day + headline':(r126>.8)&up&news,'above 200d, monthly dip':(cl>m200)&(r21<.1),'below 200d, monthly dip':(cl<m200)&(r21<.1)}.items(): ev(lab,q_)
