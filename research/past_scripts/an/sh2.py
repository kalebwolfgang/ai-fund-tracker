src=open('/home/claude/an/sec.py').read().split("if __name__")[0]; exec(src)
for nm,X,sg in(('categories',CAT,SG),('sectors',F[SEC],sig(F[SEC]))):
    for k in('3-month gain','1-month gain','6-month gain','MACD height','near 1-year high'):
        for H in(5,21):
            x=X.values; s=sg[k].reindex(columns=X.columns).values; o=[]
            for i in range(130,n-H-1):
                kk=np.where(np.isfinite(s[i]))[0]; f=x[i+1+H]/x[i+1]-1; p=kk[np.argsort(s[i][kk])[:3]]; t=kk[np.argsort(-s[i][kk])[:3]]; o.append((i,f[p].mean(),spy[i+1+H]/spy[i+1]-1,f[t].mean()))
            z=pd.DataFrame(o,columns='i r s t'.split()); a=-z.r-.0005; d=z.s-z.r-.001; e=z.t-z.r-.001; N=len(z)/H; g=lambda v:f'{v.mean()*100:+.2f} t {v.mean()/v.std()*N**.5:.1f}'; print(f'{nm:10s} weakest 3 by {k:18s} hold {H:2d}: they made {z.r.mean()*100:+.2f} SPY {z.s.mean()*100:+.2f} | short alone {g(a)} | short + own SPY {g(d)} | own strongest, short weakest {g(e)}')
# sell signals on record
import csv,json
from collector import prices
P_=json.load(open('docs/data/paper.json')); sc={(t['signal'],t['date'],t['id']) for t in P_['trades']}; sym=market.symbols_by_id(); led=list(csv.DictReader(open('data/paper/signals.csv'))); T2=market.total_returns(set(sym.values()),'stocks'); et=market.total_returns({'SPY','QQQ'}); D=sorted(et['SPY']); last=D[-1]
for r in led:
    if r['side']=='sell' and r['kind']=='stock' and (r['signal'],r['date'],r['id']) in sc:
        s=sym.get(r['id'],''); b=prices.first_close(r['known_at'],D); t=T2.get(s,{})
        if b and b!=last and b in t and last in t: print(r['signal'],s,r['name'][:25],'known',r['known_at'],'short',b,round(-(t[last]/t[b]-1)*100,1),'SPY',round((et['SPY'][last]/et['SPY'][b]-1)*100,1),r['detail'][:80])
        else: print(r['signal'],s,r['name'][:25],r['known_at'],'no entry yet or no price',b)
