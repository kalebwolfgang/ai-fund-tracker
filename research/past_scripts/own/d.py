from b import *; px,L,spy,O,MV=pickle.load(open('o.pkl','rb'))
o,al=O['theme'],O['all']; S=pd.read_csv(D+'stocks.csv.xz',dtype=str).set_index('k'); us=set(M.k.unique()); c=L.fillna(0).cumsum(); I=px.index
tot=[]
for a,b_ in(('2020-12','2021-12'),('2021-12','2022-12'),('2022-12','2023-12'),('2023-12','2024-12'),('2024-12','2025-12'),('2025-12','2026-07')):
    i,j=I.get_loc(a),I.get_loc(b_)
    u=[k for k in px.columns if k in us and px[k].iloc[i]>3 and al[k].iloc[i]>=3]
    r=(np.exp(c[u].iloc[j]-c[u].iloc[i])-1)
    chk=r.sort_values(ascending=False); ow=(o[u].iloc[i]>=1); sp=np.exp(spy.iloc[i+1:j+1].sum())-1
    line=[f'{b_[:4]}',len(u),f'owned by theme fund {ow.mean()*100:.0f}%']
    for n in(50,100,200): line.append(f'top{n}: {ow[chk.index[:n]].mean()*100:.0f}%')
    line.append(f'avg owned {r[ow].mean()*100:.1f} median {r[ow].median()*100:.1f} | avg not {r[~ow].mean()*100:.1f} median {r[~ow].median()*100:.1f} | SPY {sp*100:.1f} | beat SPY owned {(r[ow]>sp).mean()*100:.0f} not {(r[~ow]>sp).mean()*100:.0f} | doubled owned {(r[ow]>1).mean()*100:.1f}% not {(r[~ow]>1).mean()*100:.1f}%')
    miss=[k for k in chk.index[:100] if not ow[k]]; late=[]
    for k in miss:
        q=np.where(o[k].iloc[i+1:j+1].values>=1)[0]
        if len(q): t=i+1+q[0]; late.append((k,(np.exp(c[k].iloc[j]-c[k].iloc[t])-1)))
    line.append(f'missed of top100 {len(miss)}, picked up during year {len(late)}, typical gain left {np.median([x[1] for x in late])*100 if late else 0:.0f}%')
    print(*line); print('   missed:',[(S.name.get(k,k)[:22] if isinstance(S.name,pd.Series) else S.loc[k,'name'][:22],round(r[k]*100)) for k in miss[:12]])
    tot.append((ow.mean(),ow[chk.index[:100]].mean(),r[ow].mean(),r[~ow].mean(),sp))
print(np.round(np.mean(tot,0)*100,1))
# trends made from everything vs only theme-owned: best trends of the year, does limiting change the group's gain?
