exec(open('r1.py').read().split("if __name__")[0])
c,M,P=feats(m,X); lm=np.log(M.values); idx=m.index.values; D=len(m); ma=lambda Z,k:Z.rolling(k,min_periods=k).mean()
upd=(X>0).where(X.notna()).mean(axis=1); off=M/M.rolling(252,min_periods=126).max()-1; rec=lambda b,k:b.rolling(k,min_periods=1).max()>0
def ev(sig,H,start=300):
    o=[];nx=start; s=np.where(sig)[0]
    for d in s:
        if d<nx or d+1>=D: continue
        o.append(d); nx=d+H
    return o
def rule(drop,win,br,n,days,trend): 
    s=rec(off<-drop,win)&((upd>=br).rolling(days).sum()>=n); return (s&(M>ma(M,trend)) if trend else s).fillna(False).values
def res(es,H): return np.array([np.exp(lm[min(d+1+H,D-1)]-lm[d+1])-1 if d+1+H<D else np.nan for d in es])
print('NEIGHBOURS: drop, lookback, share up, how many days, in how many days, above avg | hits by horizon 63/126/252, events (<1977 | >=1977)'); R=[]
for drop in(.08,.10,.12,.15):
    for br in(.85,.9,.95):
        for n,days in((2,10),(3,10),(4,10),(3,15),(4,15)):
            for tr in(50,200):
                s=rule(drop,42,br,n,days,tr); o=[drop,br,n,days,tr]
                for H in(63,126,252):
                    es=ev(s,H); r=res(es,H); k=~np.isnan(r); r=r[k]; y=idx[np.array(es,int)][k] if len(es) else np.array([]); a=y<19770101; o+=[f'{(r>0).sum()}/{len(r)}',f'{(r[a]>0).sum()}/{a.sum()}|{(r[~a]>0).sum()}/{(~a).sum()}',round(r.mean()*100,1) if len(r) else 0]
                R.append(o)
R=pd.DataFrame(R,columns='drop br n days ma h63 s63 a63 h126 s126 a126 h252 s252 a252'.split()); num=lambda c_:R[c_].str.split('/').apply(lambda x:int(x[0])/max(int(x[1]),1)); print('all 120 neighbours, mean hit 3/6/12mo:',[round(num(q).mean()*100) for q in('h63','h126','h252')],'min',[round(num(q).min()*100) for q in('h63','h126','h252')]); print(R[(R.ma==200)&(R.br==.9)].to_string(index=False))
base={H:np.nanmean(res(range(300,D-H-2),H)>0) for H in(63,126,252)}; print('normal',{k:round(v*100) for k,v in base.items()})
s=rule(.10,42,.9,4,10,200); 
for H in(126,):
    es=ev(s,H); print('EVERY TIME, 10% drop + 4 of 10 days with 90%+ of industries up + above 200d'); print([(int(idx[d+1]),*[round(float(res([d],h)[0])*100,1) for h in(21,63,126,252)],round(float((np.exp(lm[d+1:d+1+H].min()-lm[d+1])-1)*100),1)) for d in es])
# luck for this family: same number of random starts in the same kind of time (after a 10% drop) 
rng=np.random.default_rng(0); pool=np.where(rec(off<-.10,42).values)[0]; pool=pool[(pool>300)&(pool<D-260)]
for H in(63,126,252):
    es=[d for d in ev(s,H) if d+1+H<D]; k=(res(es,H)>0).sum(); h=res(pool,H); base_=np.mean(h>0); from math import comb; p=sum(comb(len(es),j)*base_**j*(1-base_)**(len(es)-j) for j in range(k,len(es)+1)); print(H,f'{k}/{len(es)} hits; any day after a 10% drop hits {base_*100:.0f}%, chance by luck {p*100:.2f}% (before counting that we searched)')
# what to buy when it fires
e=np.log1p(X).sub(np.log1p(m),axis=0); lx=np.log1p(X.fillna(0)).cumsum().values; ok=X.notna().values
def rank_by(d):
    a=lambda k:lx[d]-lx[d-k]; hi=np.max(lx[d-251:d+1],axis=0); Z=X.values[d-251:d+1]; b=np.array([np.cov(np.nan_to_num(Z[:,j]),m.values[d-251:d+1])[0,1] for j in range(49)])/m.values[d-251:d+1].var(); pk=np.where(ok[d]&ok[d-251],1,np.nan)
    j=int(np.argmin(lm[d-62:d+1]))+d-62; return {'fell most from high':-(lx[d]-hi)*pk,'held up best':(lx[d]-hi)*pk,'highest risk':b*pk,'strongest since the low':(lx[d]-lx[j])*pk,'strongest 6mo':a(126)*pk,'strongest 12mo':a(252)*pk,'weakest 12mo':-a(252)*pk,'steadiest (lowest risk)':-b*pk}
for H in(63,126,252):
    es=[d for d in ev(s,H) if d+1+H<D and d>300]; O={}
    for d in es:
        for k,v in rank_by(d).items(): t=np.argsort(-np.nan_to_num(v,nan=-9e9))[:5]; r=np.exp(lx[d+1+H][t]-lx[d+1][t]).mean()-1; O.setdefault(k,[]).append((r,r-(np.exp(lm[d+1+H]-lm[d+1])-1)))
    print('BUY 5 industries, hold',H,{k:(f'up {sum(x>0 for x,_ in v)}/{len(v)}',f'beat mkt {sum(y>0 for _,y in v)}/{len(v)}',f'avg {np.mean([x for x,_ in v])*100:.0f}% vs +{np.mean([y for _,y in v])*100:.1f}') for k,v in O.items()})
pickle.dump((s,),open('R2.pkl','wb'))
# NOW: stocks' breadth matched to the industry version on 1980-2015
S,_=pickle.load(open('SP.pkl','rb')); r=S.pct_change(fill_method=None); su=(r>0).where(r.notna()&(r!=0)).mean(axis=1).rename('s'); J=pd.concat([su,upd.rename('i')],axis=1).dropna(); J=J[J.index>19800101]; q=(J.i>=.9).mean(); th=J.s.quantile(1-q); print('stock share up that matches 90%% of industries up: %.2f (days %.1f%%)'%(th,q*100),'agree',round(((J.s>=th)&(J.i>=.9)).sum()/(J.i>=.9).sum(),2))
T,_=pickle.load(open('KB_T.pkl','rb')); T.index=[int(str(d)[:10].replace('-','')) for d in T.index]; k=T.pct_change(fill_method=None); ku=(k>0).where(k.notna()&(k!=0)).mean(axis=1); sp=(1+spy).cumprod(); o2=sp/sp.cummax()-1; m2=sp/ma(sp,200)-1; z=pd.DataFrame({'spy':spy*100,'off high':o2*100,'vs 200d':m2*100,'share up':ku*100}).round(1); z['broad days/10']=(ku>=th).rolling(10).sum(); print(z.tail(30).to_string()); f=(rec(o2<-.10,42))&(z['broad days/10']>=4)&(m2>0); print('fired since 2025:',list(f.index[f])); print('spring 2025',z.loc[20250408:20250530].to_string())
