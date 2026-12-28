import sys,os; os.chdir('/home/claude/long'); sys.path[:0]=['/home/claude/long']
import y26 as Y; from y26 import *
os.chdir('/home/claude/long'); import opt5 as O; os.chdir('/home/claude/ai-fund-tracker')
rows,spots,closed,path,b,days,ready=pickle.load(open('/tmp/y26.pkl','rb')); at={d:i for i,d in enumerate(days)}; area={t['topic']:t['area'] for t in tops}
out=[]
for c in closed: 
    p=next(p for p in T.replay(rows,days,px,b['SPY'],c['bought'])[0] if p['topic']==c['topic']); out.append(dict(c,area=area[c['topic']],put=p['cash']/(1-T.COST),got=p['cash']/(1-T.COST)*(1+c['ret']/100)))
for p in spots: 
    if p['topic']: put=p['cash']/(1-T.COST); out.append(dict(topic=p['topic'],area=area[p['topic']],bought=days[p['at']],sold='',reason='Still owned',put=put,got=p['worth'],ret=(p['worth']/put-1)*100,spy=(b['SPY'][ready]/b['SPY'][p['at']]-1)*100,days=ready-p['at'],stocks=p['stocks']))
out.sort(key=lambda c:(c['bought'],c['sold'] or '9')); 
print('sum of gains',sum(c['got']-c['put'] for c in out),'account gain',path[-1][1]-10000)
by=sorted(out,key=lambda c:c['got']-c['put']); [print(c['topic'],round(c['got']-c['put']),round(c['ret'])) for c in by[:5]+by[-5:]]
g={}
for c in out: g[c['area']]=g.get(c['area'],0)+c['got']-c['put']
print({k:round(v) for k,v in sorted(g.items(),key=lambda x:-x[1])}); print('sold gains',sum(c['got']-c['put'] for c in out if c['sold']),'open',sum(c['got']-c['put'] for c in out if not c['sold']))
# independent check of returns straight from the price file
import lzma,csv; H={}
for r in csv.DictReader(lzma.open(T.HISTORY,'rt')): H.setdefault(r['symbol'],{})[r['date']]=float(r['close'])
for c in out: 
    if c['sold']: 
        x=np.mean([H[s][c['sold']]/H[s][c['bought']] for s in c['stocks'] if c['sold'] in H.get(s,{}) and c['bought'] in H.get(s,{})]); y=(x*(1-.0015)**2-1)*100
        if abs(y-c['ret'])>1.5: print('differs',c['topic'],c['bought'],c['ret'],y,[s for s in c['stocks'] if c['sold'] not in H.get(s,{})])
# covered calls on the same trades
s0=at[path[0][0]]; ev=[(c['topic'],at[c['bought']],at[c['sold']] if c['sold'] else None) for c in out]; st={(c['topic'],at[c['bought']]):c['stocks'] for c in out}; mk=np.r_[0,b['SPY'][1:]/b['SPY'][:-1]-1]; F={s:T._filled(a) for s,a in px.items()}; R={s:np.r_[0,a[1:]/a[:-1]-1] for s,a in F.items()}
for m in (1.0,1.1,1.25):
    IV={s:O.ivol(np.nan_to_num(r)[:,None],m)[:,0] for s,r in R.items()}
    for nm in ('stock','cc 05%','cc 10%','cc 15%','cc 20%'):
        def pf(gg,x,y): p=np.mean([O.ST[nm](F[s][x:y+1],IV[s][x:y+1],.03) for s in st[gg,x] if F[s][x]>0],axis=0); p[-1]*=.997; return p
        p,_=O.account(ev,s0,ready+1,mk,pf); print(m,nm,round(p[-1]*10000),'drop %.0f'%((p/np.maximum.accumulate(p)-1).min()*100))
pickle.dump(out,open('/tmp/y26out.pkl','wb')); w=b['SPY'][s0:ready+1]; print('SPY drop',(w/np.maximum.accumulate(w)-1).min(),'QQQ drop',(lambda q:(q/np.maximum.accumulate(q)-1).min())(b['QQQ'][s0:ready+1]))
