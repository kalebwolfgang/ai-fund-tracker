import pandas as pd,numpy as np
G=pd.read_pickle('GR.pkl'); 
for s in('all','big','stock sites'): G[s]=(G[s+'_a']+3)/(G[s+'_e']+3)
G['lead']=G.groupby(['nk','m']).b6.rank(pct=True)
def ln(lab,q,ref):
    o=f'{lab:44s}'
    for h in('f1','f3','f6'):
        H=int(h[1]); v=[]; tt=[]
        for nk in(60,100,150):
            g=G[(G.nk==nk)]; a=g[q&ref].groupby('m')[h].mean(); b=g[ref].groupby('m')[h].mean() if lab!='all of them' else 0; d=(a-b).dropna(); v.append(d.mean()); tt.append(d.mean()/d.std()*np.sqrt(len(d)/H))
        x=G[q&ref][h].dropna(); o+=f' | {h} {np.mean(v)*100:+5.1f} t{np.mean(tt):4.1f} beatSPY {(x>0).mean()*100:.0f}%'
    x=G[q&ref&(G.nk==100)]; print(o,'n',int((q&ref).sum()/3))
print('GROUPS (no hindsight),',G.m.min(),G.m.max(),'against SPY; rows below each base = difference from the base')
for lab,ref in {'every group':G.n>0,'leaders (top fifth, 6mo)':G.lead>.8,'up 30+ ahead of SPY in 6mo':G.b6>.3,'just starting: ahead 1-10 in 3mo, not in 12mo':(G.b3>.01)&(G.b3<.10)&(G.b12<0)}.items():
    print('\n##',lab); T=G.n>0; ln('all of them',T,ref)
    for s in('all','big','stock sites'):
        cov=(G[s+'_e']>=2)
        ln(f'{s}: quiet (<.7x)',cov&(G[s]<.7),ref); ln(f'{s}: normal',cov&(G[s]>=.7)&(G[s]<1.4),ref); ln(f'{s}: 1.5x+',cov&(G[s]>=1.5),ref); ln(f'{s}: 2x+',cov&(G[s]>=2),ref); ln(f'{s}: 3x+',cov&(G[s]>=3),ref)
    ln('3 months of coverage 1.5x+',(G.w3>=1.5),ref); ln('3 months 2x+',(G.w3>=2),ref); ln('hardly any coverage (<2 a month expected)',G['all_e']<2,ref); ln('funds buying + quiet',(G.net>G.net.quantile(.7))&(G['all']<.9),ref); ln('funds buying + loud',(G.net>G.net.quantile(.7))&(G['all']>=1.5),ref); ln('funds buying',(G.net>G.net.quantile(.7)),ref)
