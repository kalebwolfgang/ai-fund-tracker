src=open('r1.py').read().split("for H_ in(3,5):")[0]; exec(src)
def tab(name,fn,H_=5):
    o=[]
    for i in range(5,len(days)-2):
        j=min(i+1+H_,len(days)-1)
        if j-(i+1)<2: continue
        m=fn(*sig(i)).fillna(False).astype(bool)&held; b,e_=days[i+1],days[j]; r=(P.loc[e_]/P.loc[b]-1)[m[m].index].dropna().mean()*100; s=(C.SPY[e_]/C.SPY[b]-1)*100; q=(C.QQQ[e_]/C.QQQ[b]-1)*100; o.append('%s>%s %+.1f(%+.1f/%+.1f)'%(b[8:],e_[8:],r,r-s,r-q))
    print(name,'\n  ',' | '.join(o))
tab('snap-back',lambda s,q,c,qc,cr,cq,v:(q<=.2)&(O>=5)); tab('quiet laggard',lambda s,q,c,qc,cr,cq,v:(q<=.2)&(v<1.5)&(O>=2)); tab('small funds',lambda s,q,c,qc,cr,cq,v:bs)
