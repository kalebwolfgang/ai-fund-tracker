from owned import *
# same groups test: every stock with a price vs only theme-owned at the time
allk={s:0 for s in g}
for st in('2025-07-15','2026-01-02'):
    si=days.index(st); a=[]; o_=[]
    f0=first_owned
    for ng in range(50,151,10):
        o_.append(blind(st,ng,['topic'],1)[3:6])
    import builtins
    globals()['first_owned']=lambda kinds,least,months:{s:(0 if np.isfinite(g[s][:si+1]).any() else int(np.argmax(np.isfinite(g[s])))) for s in g}
    import owned; owned.first_owned=globals()['first_owned']
    for ng in range(50,151,10): a.append(owned.blind(st,ng,['topic'],1)[3:6])
    owned.first_owned=f0; globals()['first_owned']=f0
    print(st,'SPY %.1f'%((b['SPY'][ready]/b['SPY'][si]-1)*100),'owned only',np.round(np.mean(o_,0),1),'range',np.round([min(x[0] for x in o_),max(x[0] for x in o_)]),'| all priced',np.round(np.mean(a,0),1),'range',np.round([min(x[0] for x in a),max(x[0] for x in a)]))
