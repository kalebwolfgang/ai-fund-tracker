exec(open('/home/claude/long/nx1.py').read().split("if __name__")[0])
G,rG,VG,t=pickle.load(open('/tmp/nx.pkl','rb'))
# funds, at most 60 at a time (the vote packs columns into 64 bits)
pick=[e for e in 'CIBR BUG WCBR HACK XTL KNCT NXTG CLOU SKYY FCLD IGV WCLD XITK AIQ CHAT BAI SMH SOXX PSI DRAM GRID PAVE AIRR POWR NLR URA PWRD SHLD PPA MISL ITA IDEF FITE XAR ARKX UFO NASA WAR ORBX MARS XBI IBB HELX WDNA JDOC XLV IHI XLF XLI XLE XLU XLP XLY XLB XLRE XLC XLK QQQ IWM RSP EEM EFA KWEB CQQQ BOTZ ROBT WQTM GLD IDRV QTEC PTF MOO ILDR IYT KRE'.split() if e in rE]
pick=pick[:62]; print(len(pick)); VE=vote(rE[pick],'e'); te=table(rE[pick],VE,lambda g:''); print(te.sort_values(['now','r63'],ascending=False).head(34).drop(columns='name').to_string(index=False)); pickle.dump((VE,te),open('/tmp/nxe.pkl','wb'))
# fresh turn-ons: what came next
def fresh(X,m,V,o_,lab,hz=(13,26,52),per=5):
    pass
beds={'INDUSTRIES since 1930':(A[0],mA,19300101,1000,[0]),'THEME FUNDS since 2012':(r,mm,20120101,int((r.index<20120101).sum()),[0])}
for nm,(X,m,st0,start,offs) in beds.items():
    c,x,R,z,L,xs=defs(X,m,0); B=Bed(X,m,c,x,R,z,[(st0,20991231)],start=start,off=0); V=held(B,L,xs,[]); ret=B.ret; mk=B.mk; W=len(V); ev={k:[] for k in(13,26,52)}; ds=[]; allv={k:[] for k in(13,26,52)}
    for g in range(V.shape[1]):
        last=-99
        for w in range(26,W-1):
            for k in ev:
                if w%4==0 and w+k<W and B.names is not None: allv[k].append(np.prod(1+ret[w:w+k,g])-np.prod(1+mk[w:w+k]))
            if V[w,g]>=.5 and V[w-5:w-3,g].max()<.3 and w-last>26:
                last=w; ds.append(int(B.d[w]))
                for k in ev:
                    if w+k<W: ev[k].append((np.prod(1+ret[w:w+k,g])-1,np.prod(1+mk[w:w+k])-1))
    print('\n',nm,'fresh turn-ons',len(ds)); 
    for k in ev:
        e=np.array(ev[k]); d_=e[:,0]-e[:,1]; a_=np.array(allv[k]); print(f'  {k} wks: n {len(e)} beat market {(d_>0).mean():.0%} avg {d_.mean()*100:.1f} median {np.median(d_)*100:.1f} | made money {(e[:,0]>0).mean():.0%} | beat by 10+ {(d_>.1).mean():.0%} lost by 10+ {(d_<-.1).mean():.0%} || any time beat {(a_>0).mean():.0%} avg {a_.mean()*100:.1f} by10+ {(a_>.1).mean():.0%}')
# fund buying and ownership for each found group
D=pd.read_pickle('/tmp/chose.pkl'); act=D[(D['style']=='active')&np.isfinite(D.usd)]
mv=pd.read_csv(H+'data/sec_funds/moves.csv.xz'); st_=pd.read_csv(H+'data/sec_funds/stocks.csv.xz'); mv=mv[mv.kind=='active']; ms=sorted(mv.mon.unique()); tk=st_.sort_values('last').drop_duplicates('ticker',keep='last').set_index('ticker').k
qn=lambda a,b:mv[mv.mon.isin(ms[a:b] if b else ms[a:])].groupby('k')[['holders','n_new','n_out']].sum(); q1,q0,q4=qn(-3,None),qn(-6,-3),qn(-15,-12)
o=[]
for g,m_ in G.items():
    a_=act[act.t.isin(m_)]; n=a_.groupby('co').usd.sum(); ks=[tk[x_] for x_ in m_ if x_ in tk.index]; f=lambda q,c_:q[c_].reindex(ks).fillna(0).sum(); med=(q1.holders.reindex(ks)/q4.holders.reindex(ks)-1).median()*100
    o.append([g,round(a_.usd.sum()/1e6,1),(n>1e5).sum(),(n<-1e5).sum(),round(med),round((f(q1,'n_new')-f(q1,'n_out'))/max(f(q1,'holders'),1)*100,1)])
F_=pd.DataFrame(o,columns='g mgr$M cos_in cos_out owners12mo% netnew%'.split()); print('median group owners12mo',F_['owners12mo%'].median(),'netnew',F_['netnew%'].median())
z=t.merge(F_,on='g'); z['ch']=z.now-z['1mo']; z['name']=z.name.str[:52]; print(z[(z.now>=.3)|(z.r21>15)].sort_values('now',ascending=False).drop(columns=['2wk','lowday','r5','r250']).to_string(index=False))
for g in (34,60,16,14,26,37,49,62-0): 
    if g in G: print(g,G[g]); print('   ',act[act.t.isin(G[g])].groupby(['t','co']).usd.sum().div(1e6).round(1).loc[lambda s:s.abs()>.3].to_dict())
