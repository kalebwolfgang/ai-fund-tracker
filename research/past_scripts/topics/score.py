exec(open('/home/claude/long/nx1.py').read().split("if __name__")[0])
import collections
rows=json.load(open('/home/claude/topics/rows.json')); al={x for r_ in rows for x in r_[3].split()}
print('missing',[x for x in al if x not in rT.columns]); print('young',{x:int(T[x].first_valid_index()) for x in al if x in rT and T[x].notna().sum()<380})
PXX=pd.read_csv(H+'data/market/history/us_stocks_2y.csv.xz'); print('ORA last',PXX[PXX.symbol=='ORA'].close.iloc[-1],[c for c in PXX.columns]); 
X=pd.DataFrame({r_[1]:rT[[x for x in r_[3].split() if x in rT]].clip(-.5,1).mean(axis=1) for r_ in rows}); print('topics with no data at start',[c0 for c0 in X if X[c0].isna().sum()>5]); X=X.fillna(0)
P=(1+X).cumprod(); order=(P.iloc[-1]/P.iloc[-127]).sort_values().index; Vs=[]
for b in (order[::2],order[1::2]): Vs.append(vote(X[list(b)],''))
V=pd.concat(Vs,axis=1); print(V.index[-1]); t=table(X[V.columns],V,lambda g:'').set_index('g').loc[[r_[1] for r_ in rows]]
# other split, to see how much the grouping matters
half=len(order)//2; rng=np.random.default_rng(1); pm=rng.permutation(order); V2=pd.concat([vote(X[list(pm[:half])],''),vote(X[list(pm[half:])],'')],axis=1); d=(V2.iloc[-1]-V.iloc[-1]).abs(); print('different split: max change',round(d.max(),2),'over .15:',(d>.15).sum())
co={}
for r_ in rows:
    ex_=set(r_[3].split()); co[r_[1]]=len({h['company'] for s in S if s['ticker'] in ex_ for h in s['holders']})
sp=(1+km).cumprod(); g=lambda k:(sp.iloc[-1]/sp.iloc[-1-k]-1)*100
out=[]
for r_ in rows:
    q=t.loc[r_[1]]; n,m1=q.now,q['1mo']; st_='On' if n>=.4 else ('Off' if n<.1 else ('Warming up' if n>m1 else 'Fading')); out.append(dict(area=r_[0],topic=r_[1],what=r_[2],stocks=r_[3].replace(' ',', '),status=st_,score=round(float(n),2),month_ago=round(float(m1),2),r1=round(float(P[r_[1]].iloc[-1]/P[r_[1]].iloc[-22]-1),3),r3=round(float(P[r_[1]].iloc[-1]/P[r_[1]].iloc[-64]-1),3),r12=round(float(P[r_[1]].iloc[-1]/P[r_[1]].iloc[-251]-1),3),companies=co[r_[1]]))
json.dump(out,open('/home/claude/topics/out.json','w')); D=pd.DataFrame(out); print('SPY',g(21),g(63),g(250)); print(D.status.value_counts()); print(D.drop(columns='what').to_string()); print(D.groupby('area').size())
