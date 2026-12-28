src=open('/home/claude/an/tl.py').read().split("ALL=F;")[0]; exec(src)
exec("def sma"+open('/home/claude/an/tl.py').read().split("def sma",1)[1].split("if __name__=='__main__'")[0])
B=E.SPY; st=126; bb=(B/B.iloc[st-1]).values[st:]; f=lambda p:(p[-1]-1)*100; R=CAT.div(B,axis=0)
print('hold every category equally %.0f%%, SPY %.0f%%, QQQ %.0f%%'%((np.prod(1+CR.values[st:].mean(1))-1)*100,f(bb),(E.QQQ.iloc[-1]/E.QQQ.iloc[st-1]-1)*100))
print('RATIO LINE: average length down, most categories at once across'); print(pd.DataFrame({c:{k:round(f(port(R>sma(R,k),CAT,B,st,cap=c)[0])) for k in(30,40,50,60,80,100,120)} for c in(2,3,4,5,6,8,10)}).to_string())
rl=rules(CAT,B); pick=['Beating SPY: ratio above its 100-day','MACD weekly above zero','Ratio at 6-month high, out below its 100-day','10 points ahead in 3 months, out when ratio breaks 100-day','Price above 50-day average','20-day above 50-day','Price above 100-day average']
print('LEAVE OUT'); 
for k in pick: print(' %-58s'%k,'all %.0f'%f(port(rl[k],CAT,B,st)[0]),{o:round(f(port(rl[k].drop(columns=o),CAT.drop(columns=o),B,st)[0])) for o in('Cybersecurity','Semiconductors and memory','Space')},'without all three',round(f(port(rl[k].drop(columns=['Cybersecurity','Semiconductors and memory','Space']),CAT.drop(columns=['Cybersecurity','Semiconductors and memory','Space']),B,st)[0])))
rng=np.random.default_rng(5); print('LUCK: same flags slid to random dates and given to random categories')
for k in pick[:5]:
    o=rl[k].values[st:]; real=f(port(rl[k],CAT,B,st)[0]); L=[]
    for _ in range(300):
        z=np.roll(o,rng.integers(20,len(o)-20),axis=0)[:,rng.permutation(o.shape[1])]; w=np.zeros(rl[k].shape,bool); w[st:]=z; L.append(f(port(pd.DataFrame(w,CAT.index,CAT.columns),CAT,B,st)[0]))
    L=np.array(L); print(' %-58s real %.0f random median %.0f best 5%% %.0f chance %.1f%%'%(k,real,np.median(L),np.percentile(L,95),(L>=real).mean()*100))
print('FILTERS on the ratio line'); base=R>sma(R,100); ah=(CAT/CAT.shift(63)-1).sub(B/B.shift(63)-1,axis=0)
for nm,x in(('none',True),('+ 60%+ of its stocks above their 50-day',B50>=.6),('+ price above its 50-day',CAT>sma(CAT,50)),('+ ratio line rising (10 days)',sma(R,100)>sma(R,100).shift(10)),('+ ahead of SPY by 5+ in 3 months',ah>.05),('+ ahead of SPY by 10+ in 3 months',ah>.10),('+ MACD of price up',(lambda m:m>m.ewm(span=9,adjust=False).mean())(CAT.ewm(span=12,adjust=False).mean()-CAT.ewm(span=26,adjust=False).mean()))):
    on=base&x if x is not True else base; p,dd,t=port(on,CAT,B,st); T=trades(on,CAT,B,st); print(' %-45s total %.0f drop %.0f trades %d win %.0f%% edge %.1f'%(nm,f(p),dd*100,len(T),(T.r>T.s).mean()*100,(T.r-T.s).mean()*100))
on=base; T=trades(on,CAT,B,st); T['x']=T.r-T.s; print('ratio 100: big ones'); print((T.nlargest(8,'x').assign(r=lambda d:d.r*100,s=lambda d:d.s*100,x=lambda d:d.x*100)).round(0).to_string()); print('losers avg',round(T[T.x<0].x.mean()*100,1),'winners avg',round(T[T.x>0].x.mean()*100,1),'top5 share',round(T.x.nlargest(5).sum()*100),'of',round(T.x.sum()*100))
# real funds: CIBR
c=F['CIBR']; r=c/B
for k in(50,100): 
    o=(r>sma(r,k)); d=[x for x in days if x>'2026-04-10']; e=next(x for i,x in enumerate(d) if o[x]); i=days.index(e); print('CIBR ratio above',k,'day from',e,'buy',days[i+1],'to now %.0f%%'%((c.iloc[-1]/c.iloc[i+1]-1)*100),'SPY %.0f%%'%((B.iloc[-1]/B.iloc[i+1]-1)*100),'still on every day',bool(o.iloc[i:].all()),'days off',int((~o.iloc[i:]).sum()))
i=days.index([x for x in days if x<='2026-04-10'][-1]); print('CIBR year low to now %.0f%%'%((c.iloc[-1]/c.iloc[i]-1)*100)); print('flagged now',[(k,'%.0f%%'%(ah[k].iloc[-1]*100)) for k in cats if base[k].iloc[-1]])
