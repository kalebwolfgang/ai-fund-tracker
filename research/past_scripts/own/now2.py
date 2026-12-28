import sys; sys.path.insert(0,'/home/claude/own'); from now import *
j=json.load(open('docs/data/moves/2026-12.json')); fr=pd.read_csv('funds.csv').set_index('ticker'); home={s['id']:s['trend'] for s in S}
print('moves',len(j['moves']),j['moves'][0],min(m[0] for m in j['moves']),max(m[0] for m in j['moves']),fr.columns.tolist()[:12])
fl=j['funds']; B=collections.defaultdict(collections.Counter)
for m in j['moves']:
    d,f,k,s=m[:4]; f=fl[f] if isinstance(f,int) else f; f=f[0] if isinstance(f,list) else f
    t=home.get(s); 
    if t: B[t][k]+=1; B[t]['idx' if fr.get('type',pd.Series()).get(f)=='index' else 'x']+=1
tot=collections.Counter(); [tot.update(b_) for b_ in B.values()]; print('all',tot, 'buy share',round((tot[0]+tot[1])/(tot[0]+tot[1]+tot[2]+tot[3])*100))
nm=[x['topic'] for x in tt]
for t in ['Finding weak spots','Device protection','Firewalls','Logins and identity','Data protection and backup','Government cyber contractors','Business services','Hospitals and health insurers','Big drug makers','Medical devices','Lab tools','Web traffic and edge','Weight loss drugs','Brain drugs','Payment apps','Games and streaming','Restaurants','Real estate','Big defense','Defense electronics','Nuclear plant owners','Network switches','Phone and cable companies','Aircraft parts','Grid builders','Cooling','Heart, kidney and liver drugs','Quantum-safe security','Quantum computers','Memory chips','Warehouse robots','Drones']:
    k=nm.index(t); m=tt[k]['main']; r=[(x,T._filled(G[x])) for x in m]; g=lambda a,d:a[i]/a[i-d]-1; sp=lambda d:np.prod(1+sr[i-d+1:i+1])-1
    e=sorted([(x,g(a,21)-sp(21)) for x,a in r],key=lambda z:-z[1]); b_=B[t]; n=b_[0]+b_[1]+b_[2]+b_[3]
    print(f"{t:32s} beat SPY 1mo {sum(z[1]>0 for z in e)}/{len(e)} middle {np.median([z[1] for z in e])*100:+.0f} 3mo middle {np.nanmedian([g(a,63)-sp(63) for x,a in r])*100:+.0f} | funds new {b_[0]} more {b_[1]} out {b_[2]} cut {b_[3]} buys {100*(b_[0]+b_[1])/max(n,1):.0f}% |",[(x,round(v*100)) for x,v in e[:5]],[(x,round(v*100)) for x,v in e[-2:]])
print('SPY 1mo %.1f 3mo %.1f'%((np.prod(1+sr[i-20:i+1])-1)*100,(np.prod(1+sr[i-62:i+1])-1)*100))
