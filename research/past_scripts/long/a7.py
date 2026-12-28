exec(open('ex.py').read().split("print('=== THEME FUNDS')")[0].split("def exam")[0])
import time
c1,nt,x1,R1,P1,z1=feats(A[0],A[1]) if False else (A[2],A[3],A[4],A[5],A[6],A[7]); m1=A[1].copy(); m1.index=A[0].index
c2,_,x2,R2,P2,z2=feats(r,mm)
# extra ingredients on both: plain price trend, the group's own slump, how many leaders there are
def more(c,X,m,P,R):
    ok=X.notna(); sm=lambda Z,k:Z.rolling(k,min_periods=k).mean(); e=np.log1p(X).sub(np.log1p(m),axis=0); sd=e.rolling(126,min_periods=100).std()
    c=dict(c); j=(e/sd.shift(1)).rolling(63).max(); q={'very quiet: no 2.5x day in 3mo':j<2.5,'price at 1yr high':P>=.97*P.rolling(252,min_periods=200).max(),'price up over 12mo':P>P.shift(252),'price up over 3mo':P>P.shift(63),'price fell over 12mo':P<P.shift(252),'20d over 50d':sm(P,20)>sm(P,50),'50d over 200d':sm(P,50)>sm(P,200),'daily MACD up':(lambda k:k>k.ewm(span=9,adjust=False).mean())(P.ewm(span=12,adjust=False).mean()-P.ewm(span=26,adjust=False).mean()),'daily MACD below zero':P.ewm(span=12,adjust=False).mean()<P.ewm(span=26,adjust=False).mean(),'RSI-style: up under 60% of last 14d':(X>0).where(ok).rolling(14).mean()<.6,'less jumpy than most':sd.rank(axis=1,pct=True)<.5,'jumpier than most':sd.rank(axis=1,pct=True)>.5,
     'lead older than 6mo':np.log(R.shift(126)/R.shift(252))>0,'lead is new (behind 6-12mo ago)':np.log(R.shift(126)/R.shift(252))<0}
    for k,v in q.items(): c[k]=(v&ok).fillna(False).astype(bool)
    return c
c1=more(c1,A[0],m1,P1,R1); c2=more(c2,r,mm,P2,R2)
E1=[(19630701,19941231),(19950101,20091231),(20100101,20251231)]; E2=[(20120101,20181231),(20190101,20261231)]
b1=[Bed(A[0],m1,c1,x1,R1,z1,E1,off=o) for o in(0,2)]; s0=int((r.index<20120101).sum()); b2=[Bed(r,mm,c2,x2,R2,z2,E2,start=s0,off=o) for o in range(5)]
B=b1[0]; ru=np.array(allrules(len(c1),nt,len(B.xn),caps=(3,))); t=time.time()
def go(bs,ru): return np.mean([b.run(ru) for b in bs],axis=0)
o1=go(b1,ru); o2=go(b2,ru); print('rules',len(ru),'sec %.0f'%(time.time()-t))
O=np.concatenate([o1,o2],1); T=O[:,:,6]; Y=O[:,:,0]*5200; ok=(O[:,:,3]>.4).all(1); print('usable',ok.sum(),'median extra/yr',np.median(Y[ok],0).round(2))
w=np.where(ok,T.min(1),-9); wy=np.where(ok,Y.min(1),-99); top=np.argsort(-w)
for i in top[:12]: print('extra',Y[i].round(1),'t',T[i].round(1),'held %.1f/%.1f tr/yr %.0f'%(O[i,1,3],O[i,4,3],O[i,4,2]),B.nm(ru[i]))
F=[]
for k in range(len(c1)):
    h=(ru[ok][:,:3]==k).any(1); d=O[ok][:,:,5][h].mean(0)*5200-O[ok][:,:,5][~h].mean(0)*5200; F.append((B.names[k],*d.round(1),round(d.min(),1)))
F=pd.DataFrame(F,columns='what e63 e95 e10 th12 th19 worst'.split()).sort_values('worst',ascending=False); print(F.head(14).to_string(index=False)); print(F.tail(10).to_string(index=False))
print('EXITS',*[(B.xn[k],(O[ok&(ru[:,3]==k)][:,:,5].mean(0)*5200).round(1).tolist()) for k in range(len(B.xn))],sep='\n ')
print('count min t>0.5',(w>.5).sum(),'>1',(w>1).sum(),'best',w.max().round(2))
rng=np.random.default_rng(3); res=[]
sub=ru[ok]
for q in range(12):
    keep=[(b,b.ret) for b in b1+b2]
    for bs in(b1,b2):
        k=int(rng.integers(120,bs[0].W-120)); pm=rng.permutation(bs[0].N)
        if bs is b2: pm=np.arange(bs[0].N)   # few groups with different start dates: slide in time only
        for b in bs: ex=b.ret-b.mk[:,None]; b.ret=np.ascontiguousarray((np.roll(ex,k,axis=0)[:,pm]+b.mk[:,None]).astype(np.float32))
    T2=np.concatenate([go(b1[:1],sub),go(b2,sub)],1)[:,:,6].min(1); res.append((round(float(T2.max()),2),int((T2>.5).sum()),int((T2>1).sum())))
    for b,o_ in keep: b.ret=o_
print('LUCK best / count>.5 / count>1',sorted(res)); pickle.dump((ru,O,ok,B.names,B.xn),open('A7.pkl','wb'))
