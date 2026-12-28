import pandas as pd,numpy as np
mv=pd.read_csv('data/sec_funds/moves.csv.xz'); st=pd.read_csv('data/sec_funds/stocks.csv.xz').set_index('k'); allm=sorted(mv.mon.unique()); print('months',allm[0],allm[-1])
K={'LITE':'55024U109','COHR':'19247G107','CIEN':'171779309','FN':'G3323L100','AAOI':'03823U102','AXTI':'00246W103','VIAV':'925550105','GLW':'219350105','TSEM':'M87915274','MRVL':'573874104','CRDO':'G25457105'}
def G(k,kd='active'): return mv[(mv.k==k)&(mv.kind==kd)].set_index('mon').reindex(allm)[['holders','n_new','n_up','n_down','n_out']].fillna(0).rolling(3).sum().iloc[2::3].tail(9).astype(int)
print('quarter ends',G(K['LITE']).index.tolist())
for t,k in K.items(): g=G(k); print(t,'owners',g.holders.tolist(),'new',g.n_new.tolist(),'out',g.n_out.tolist(),'up',g.n_up.tolist(),'down',g.n_down.tolist())
def rank(last):
    t=mv[mv.mon.isin(last)&(mv.kind=='active')].groupby('k')[['holders','n_new','n_out','n_up','n_down']].sum(); t=t[t.holders>=10]; w=t[t.holders.rank(pct=True)>.6]; return (w.n_new/w.holders).rank(pct=True),(w.n_new/w.holders)
r,s=rank(allm[-3:]); print('of',len(r),'well owned; new owner rank',{t:(round(r.get(k,np.nan),3),round(s.get(k,np.nan),3)) for t,k in K.items()})
r,s=rank(allm[-6:-3]); print('quarter before',{t:round(r.get(k,np.nan),3) for t,k in K.items()})
ix=G(K['LITE'],'index'); print('LITE index owners',ix.holders.tolist())
