import sys,os; sys.path[:0]=['/home/claude/long']; import io,contextlib
with contextlib.redirect_stdout(io.StringIO()):
    from y26 import *
import csv,collections,json
S=list(csv.DictReader(open('data/labels/trend_stocks.csv'))); st={r['symbol']:r['status'] for r in csv.DictReader(open('data/market/stocks_state.csv'))}
cnt=collections.Counter(s['ticker'].replace(' US','') for s in S); g_=collections.defaultdict(list); area={}
for s in S:
    t=s['ticker'].split(' ')[0] if s['ticker'].endswith((' US',' UQ',' UN')) else s['ticker']; area[s['trend']]=s['area']
    if t and ' ' not in t and st.get(t)=='ok' and s['trend']!='Other': g_[s['trend']].append(t)
L=T.levels({x for v in g_.values() for x in v}); G=T.grid(L,days)
dead=[x for x in G if np.isnan(G[x][ready-3:ready+1]).all()]
tt=[]
for k,v in g_.items():
    m=sorted({x for x in v if x in G and x not in dead and np.isfinite(G[x]).sum()>=60}); 
    if len(m)>=3: tt.append(dict(topic=k,area=area[k],main=m))
print('through',days[ready],'trends',len(tt),'of',len(set(s['trend'] for s in S))-1,'stocks',sum(len(t['main']) for t in tt),'left out',sorted(set(g for g in area)-{t['topic'] for t in tt}))
R=T.topic_returns(tt,G,len(days)); s2,f2,l2=T.score(R[:ready+1],sr[:ready+1]); i=ready
lead=np.cumsum(np.log1p(R[:ready+1])-np.log1p(sr[:ready+1])[:,None],0); ld=lambda k,t=i:np.expm1(lead[t]-lead[t-k]); pr=np.cumsum(np.log1p(R[:ready+1]),0)
if __name__=='__main__':
    D=pd.DataFrame(dict(t=[x['topic'] for x in tt],n=[len(x['main']) for x in tt],now=s2[i]*100,w1=s2[i-5]*100,m1=s2[i-21]*100,fits=f2[i],l5=ld(5)*100,l21=ld(21)*100,l63=ld(63)*100,l126=ld(126)*100,own63=np.expm1(pr[i]-pr[i-63])*100)).round(0)
    pd.set_option('display.width',220); print(D.sort_values(['now','l63'],ascending=False).head(48).to_string(index=False)); 
    print('RISING'); q=D[(D.now<60)]; q=q.assign(up=q.now-q.m1); print(q.sort_values('up',ascending=False).head(22).to_string(index=False)); print('strong last month, low score'); print(D[(D.now<60)&(D.l21>4)].sort_values('l21',ascending=False).to_string(index=False)); print('fading'); print(D[(D.m1>=60)&(D.now<D.m1-15)].to_string(index=False))
    # what usually happens to cusp trends
    n=len(tt); H=[]
    for t in range(200,i-20):
        up=s2[t]-s2[t-21]; c=(s2[t]>=.25)&(s2[t]<.6)&(up>=.15)&f2[t]&(lead[t]-lead[t-21]>0); a=(s2[t]>=.6)&f2[t]; o=(s2[t]<.6)&~c
        for lab,m in(('cusp',c),('on',a),('rest',o)):
            for j in np.where(m)[0]: H.append((lab,t,(s2[t+1:t+21,j]>=.6).any(),np.expm1(lead[t+20,j]-lead[t,j])))
    H=pd.DataFrame(H,columns='k t hit f'.split()); print(H.groupby('k').agg(n=('f','size'),reach60=('hit','mean'),f=('f','mean'),med=('f','median'),beat=('f',lambda x:(x>0).mean())).round(3)); print(H.groupby('k').t.nunique())
    j=json.load(open('docs/data/trends.json')); print('ACCOUNT BUYS',[(w['topic'],w['reason'],w['stocks'][:5]) for w in j['waiting']])
    B=sorted(j['board'],key=lambda x:-x['score']); print([(b_['topic'],round(b_['score']*100),b_['lead'],b_['state']) for b_ in B if b_['score']>=.35])
