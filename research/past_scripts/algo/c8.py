from c7 import *
S_=[q_[1][i] for i in np.load('sml_base.npz')['ix']]; ps=pd.read_pickle('c7.pkl'); p=mix(ps); y=(Z-A)/252
for k,z in(('three teams',p),('24 votes',ps[0]),('fame',ps[1]),('managers',ps[2]),('SPY',base)):
    e=z/base; dd_=e/np.maximum.accumulate(e)-1; i=dd_.argmin(); print(k,'%.1f%%/yr'%((z[-1]**(1/y)-1)*100),'worst stretch behind SPY %.0f%%, bottom %s'%(dd_.min()*100,cal[A+i]),'10k->%d'%(z[-1]*1e4), 'worst drop %.0f'%((z/np.maximum.accumulate(z)-1).min()*100))
yy=np.array([c[:7] for c in cal[A:Z+1]]); qk=pd.PeriodIndex(yy,freq='M').asfreq('Q'); 
for k,z in(('three teams',p),('24 votes',ps[0])):
    s=pd.Series(z/base,index=qk).groupby(level=0).last(); g=s/s.shift(1).fillna(1)-1; print(k,'quarters ahead',int((g>0).sum()),'of',len(g))
t=n-1
for k,Q_ in(('strength',O),('fame',Qn),('managers',Qm)):
    QQQ_['old']=Q_; clus.cache_clear(); cl=clus(t,'old'); v={}
    for N in(10,20,30):
        for c_ in(3,4):
            a=[];cn={}
            for i in np.argsort(-Q_[t])[:TOP]:
                if len(a)<N and cn.get(cl[i],0)<c_: cn[cl[i]]=cn.get(cl[i],0)+1; a.append(i)
            for i in a: v[i]=v.get(i,0)+1
    print(k,[S_[i] for i,_ in sorted(v.items(),key=lambda x:(-x[1],-Q_[t][x[0]]))[:14]])
