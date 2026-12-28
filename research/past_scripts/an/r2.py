src=open('r1.py').read().split("for H_ in(3,5):")[0]; exec(src)
def sig2(i,L=5):
    s,q,con,qc,cr,cq,v5=sig(i,L); base=vfile.iloc[max(0,vfile.index.get_loc(days[i-L])-15):vfile.index.get_loc(days[i-L])+1].median(); w=vfile.reindex(days[i-L+1:i+1]); v=w.max()/base; v[w.notna().sum()<3]=np.nan
    return s,q,con,qc,cr,cq,v
sigold=sig
for lab,S in(('month median volume',sigold),('only volume known at the time',sig2)):
    sig=S; print('==',lab)
    for H_ in(3,5):
        run('quiet laggard 2+ managers',lambda s,q,c,qc,cr,cq,v:(q<=.2)&(v<1.5)&(O>=2),H_); run('quiet laggard any stock',lambda s,q,c,qc,cr,cq,v:(q<=.2)&(v<1.5),H_)
        run('  AI/tech categories',lambda s,q,c,qc,cr,cq,v:(q<=.2)&(v<1.5)&(O>=2)&th.isin(['AI and software','Semiconductors and memory','Components and optics','Cloud and data centers','Robotics and physical AI','Quantum','Cybersecurity','Broad tech','Connectivity','China and Asia tech']),H_)
        run('  not AI/tech',lambda s,q,c,qc,cr,cq,v:(q<=.2)&(v<1.5)&(O>=2)&~th.isin(['AI and software','Semiconductors and memory','Components and optics','Cloud and data centers','Robotics and physical AI','Quantum','Cybersecurity','Broad tech','Connectivity','China and Asia tech']),H_)
        run('noisy laggard (volume 1.5x+)',lambda s,q,c,qc,cr,cq,v:(q<=.2)&(v>=1.5)&(O>=2),H_)
        run('best ideas small funds + quiet lag',lambda s,q,c,qc,cr,cq,v:best3&(q<=.35)&(v<1.5),H_)
print('volume coverage by day',vfile.notna().sum(axis=1).tail(5).to_dict())
sm=[f for f in T if tna[f]<250e6]; print('small funds',len(sm),'best ideas list',int(bs.sum()),[nm[k] for k in ids[bs&liq]][:15])
