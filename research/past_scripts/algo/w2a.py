from w2 import *
import glob
o=[]; 
for s in(1,2): o+=pickle.load(open(f'w2_{s}.pkl','rb'))
r=np.array([x[1] for x in o]); print(len(o),'recipes on 2020-23; beat SPY %.0f%%, extra/yr mean %.1f sd %.1f'%((r[:,0]>0).mean()*100,r[:,0].mean(),r[:,0].std()))
X=~(base>=.4); b=[]
for s in(0,10):
    p,_=run(base,fits&win,X,D0+s,D1,spots=12,th=.6,cap=.3); b.append(ex(p,SP[D0+s:D1+1]))
b=np.mean(b,0); print('benchmark extra %.1f IR %.2f; recipes with better IR: %.1f%%'%(*b,(r[:,1]>b[1]).mean()*100))
Y=r[:,1]; 
def eff(lab,m):
    m=np.array(m); 
    if m.sum()>30 and (~m).sum()>30: d=Y[m].mean()-Y[~m].mean(); return lab,d,d/np.sqrt(Y[m].var()/m.sum()+Y[~m].var()/(~m).sum()),m.sum()
E_=[eff('check: '+names_[i],[i in c['checks'] and c['style']!='x' for c,_ in o]) for i in gi]+[eff('market: '+names_[i],[c['mkt']==i for c,_ in o]) for i in mk]
for k in('style','basew','buyq','sellq','cap','trail','maxhold','spots','fits','szp','bonus','pow'):
    for z in sorted({c[k] for c,_ in o},key=str):
        q=[c[k]==z for c,_ in o]
        if k in('bonus','pow'): 
            st_='combo' if k=='bonus' else 'exp'; j=np.array([c['style']==st_ for c,_ in o]); a=np.array(q)&j; E_.append((f'{k}={z} (within {st_})',Y[a].mean()-Y[j&~np.array(q)].mean(),0,a.sum())); continue
        E_.append(eff(f'{k}={z}',q))
E_=pd.DataFrame([e for e in E_ if e],columns='what dIR t n'.split()).sort_values('t'); pd.set_option('display.width',200); print(E_[~E_.what.str.startswith(('check','market'))].sort_values('what').round(2).to_string(index=False)); q=E_[E_.what.str.startswith(('check','market'))].round(2); print(q.head(18).to_string(index=False)); print(q.tail(26).to_string(index=False))
