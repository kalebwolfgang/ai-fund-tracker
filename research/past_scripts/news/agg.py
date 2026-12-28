import pickle,glob,numpy as np,pandas as pd,collections; from names import ent,core; from kw import KW
A='/home/claude/ai-fund-tracker/data/labels/'
days=pd.date_range('2018-01-01','2026-12-25'); di={d.strftime('%Y%m%d'):i for i,d in enumerate(days)}; mi={d:(int(d[:4])-2018)*12+int(d[4:6])-1 for d in di}; nm=max(mi.values())+1
canon=pickle.load(open('canon.pkl','rb'))
outs=['nytimes.com','wsj.com','bloomberg.com','reuters.com','ft.com','cnbc.com','economist.com','barrons.com','marketwatch.com','forbes.com','fortune.com','businessinsider.com','washingtonpost.com','theguardian.com','bbc.com','bbc.co.uk','apnews.com','axios.com','cnn.com','asia.nikkei.com','latimes.com','techcrunch.com','theverge.com','investors.com','thestreet.com','investopedia.com','qz.com','finance.yahoo.com','fool.com','seekingalpha.com','benzinga.com','zacks.com','nasdaq.com','morningstar.com']; oi={o:i for i,o in enumerate(outs)}
tr=pd.read_csv(A+'trend_stocks.csv'); tr=tr[tr.trend!='Other']; tp=pd.read_csv(A+'topics.csv'); trends=sorted(KW); ti={t:i for i,t in enumerate(trends)}
byt=collections.defaultdict(set)
for e,n,t in ent:
    if e in canon: byt[t.replace(' US','').replace(' UQ','').replace(' UN','').replace(' UW','')].add(canon[e])
e2t=collections.defaultdict(set); e2p=collections.defaultdict(set)
for r in tr.itertuples():
    e='T:'+str(r.id if isinstance(r.id,str) else r.ticker)
    if e in canon: e2t[canon[e]].add(ti[r.trend])
for r in tp.itertuples():
    for t in str(r.main).split():
        for e in byt.get(t,()): e2p[e].add(ti[r.topic])
ND=np.zeros((len(days),len(outs)),np.float32); KD=np.zeros((len(days),len(trends),len(outs)),np.float32); TD=KD.copy(); PD=KD.copy(); MD=KD.copy()
ents=sorted(set(canon.values())); ei={e:i for i,e in enumerate(ents)}; HM=np.zeros((nm,len(ents),len(outs)),np.float32); MM=HM.copy()
HD=[]  # sparse daily headlines
for f in sorted(glob.glob('p_*.pkl')):
    H,M,K,N,ex=pickle.load(open(f,'rb'))
    for (d,o),v in N.items():
        if d in di: ND[di[d],oi[o]]+=v
    for (d,k,o),v in K.items():
        if d in di: KD[di[d],ti[k],oi[o]]+=v
    for (d,e,o),v in H.items():
        if d not in di: continue
        i,q=di[d],oi[o]; HM[mi[d],ei[e],q]+=v; HD.append((i,ei[e],q,v))
        for t in e2t.get(e,()): TD[i,t,q]+=v
        for t in e2p.get(e,()): PD[i,t,q]+=v
    for (d,e,o),v in M.items():
        if d in di: MM[mi[d],ei[e],oi[o]]+=v
    print(f,flush=True)
pickle.dump(dict(days=days,outs=outs,trends=trends,ents=ents,ND=ND,KD=KD,TD=TD,PD=PD,HM=HM,MM=MM,canon=canon,byt=dict(byt),HD=np.array(HD,np.int32)),open('agg.pkl','wb'),protocol=5)
y=days.year; print(pd.DataFrame({o:[int(ND[y==a,i].sum()/max((y==a).sum(),1)) for a in range(2018,2027)] for o,i in oi.items()},index=range(2018,2027)).T.to_string())
