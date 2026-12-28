src=open('/home/claude/an/tl.py').read().split("ALL=F;")[0]; exec(src)
exec("def sma"+open('/home/claude/an/tl.py').read().split("def sma",1)[1].split("if __name__=='__main__'")[0])
B=E.SPY; st=126; R=CAT.div(B,axis=0); f=lambda p:(p[-1]-1)*100; r=CAT.pct_change(fill_method=None)
base=R>sma(R,100)
print('cost check', {c:round(f(port(base,CAT,B,st,cost=c)[0])) for c in(0,.001,.002,.003)})
y=[i for i,d in enumerate(days) if d>='2026-01-01']; 
p,_,_=port(base,CAT,B,y[0]-1); print('2026 only: rule %.0f SPY %.0f'%(f(p),(B.iloc[-1]/B.iloc[y[0]-1]-1)*100))
for c in cats:
    w=base[c].shift(2).fillna(False).astype(bool).values[y]; a=r[c].values[y]; s=B.pct_change().values[y]
    print('%-28s 2026 full %.0f  following the line %.0f'%(c,(np.prod(1+a)-1)*100,(np.prod(1+np.where(w,a,s))-1)*100))
w=(F.CIBR/B>sma(F.CIBR/B,100)).shift(2).fillna(False).astype(bool).values[y]; a=F.CIBR.pct_change().values[y]; print('CIBR itself',(np.prod(1+a)-1)*100,'following',(np.prod(1+np.where(w,a,B.pct_change().values[y]))-1)*100, 'cash when out',(np.prod(1+np.where(w,a,0))-1)*100)
