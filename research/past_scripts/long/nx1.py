import os,sys; os.chdir('/home/claude/long'); sys.path.insert(0,'.')
src=open('v1.py').read(); src=src[:src.index("beds={")]; exec(src)
import json,glob
from scipy.cluster.hierarchy import linkage,fcluster
from scipy.spatial.distance import squareform
H='/home/claude/ai-fund-tracker/'
T,th=pd.read_pickle('KB_T.pkl')[:2]; T.index=[int(d.replace('-','')) for d in T.index]; rT=T.pct_change(fill_method=None)
ex=rT.sub(km.reindex(rT.index),axis=0)
S=json.load(open(H+'docs/data/stocks.json')); nf={s['ticker']:s['companies'] for s in S}; nm={s['ticker']:s['name'] for s in S}; thm={s['ticker']:s['theme'] for s in S}
use=[t for t in T.columns if T[t].tail(300).notna().all() and nf.get(t,0)>=2 and T[t].tail(250).pct_change().std()>.006]
W=ex[use].tail(250).clip(-.12,.12).fillna(0); 
# take out the common AI/tech swing so groups are real sub-themes: residual on first component only
C_=np.corrcoef(W.values.T); D=np.sqrt(np.clip((1-C_)/2,0,1)); np.fill_diagonal(D,0); L_=linkage(squareform(D,checks=False),'ward'); cl=fcluster(L_,70,'maxclust')
G={}
for k in np.unique(cl):
    m=[u for u,c0 in zip(use,cl) if c0==k]
    if len(m)<5: continue
    co=C_[np.ix_([use.index(t) for t in m],[use.index(t) for t in m])]; ce=pd.Series(co.mean(0),m).sort_values(ascending=False); G[k]=ce.index.tolist(); 
rG=pd.DataFrame({k:rT[m].clip(-.5,1).mean(axis=1) for k,m in G.items()}).fillna(0)
print(len(use),'stocks',len(G),'groups')
E=pd.concat([pd.read_csv(f) for f in sorted(glob.glob(H+'data/market/etf/*.csv'))]).drop_duplicates(['date','symbol'],keep='last').pivot(index='date',columns='symbol',values='close').sort_index(); E=E[E.SPY.notna()]; E.index=[int(d.replace('-','')) for d in E.index]; rE=E.pct_change(fill_method=None).clip(-.4,.6)
keepE=[c0 for c0 in E if E[c0].notna().sum()>=290]; rE=rE[keepE].reindex(km.index)
def vote(X,lab):
    X=X.reindex(km.index); pad=pd.DataFrame(0.,index=[20270101+i for i in range(8)],columns=X.columns); X2=pd.concat([X.fillna(0),pad]); m2=pd.concat([km,pd.Series(0.,index=pad.index)]); c,x,R,z,L,xs=defs(X2,m2,0); out={}
    for o in range(5):
        B=Bed(X2,m2,c,x,R,z,[(20250701,20991231)],start=126,off=o); V=held(B,L,xs,[])
        for d,v in zip(B.d,V):
            if d<20270000: out[int(d)]=v
    return pd.DataFrame(out,index=X.columns).T.sort_index()
def table(X,V,names):
    P=(1+X.reindex(km.index).fillna(0)).cumprod(); M=(1+km).cumprod(); R=P.div(M,axis=0); o=[]
    for g in X.columns:
        v=V[g]; p=P[g]; q=R[g]; ret=lambda k:(p.iloc[-1]/p.iloc[-1-k]-1)*100; on=v>=.4; st_=None
        if on.iloc[-1]: j=len(on)-1; 
        if on.iloc[-1]:
            while j>0 and on.iloc[j-1]: j-=1
            st_=int(on.index[j])
        l=p.tail(252).idxmin(); r100=q.rolling(100).mean(); o.append([g,names(g),round(v.iloc[-1],2),round(v.iloc[-11],2),round(v.iloc[-22],2),round(v.iloc[-43],2),st_,round(ret(5)),round(ret(21)),round(ret(63)),round(ret(126)),round(ret(250)),round((p.iloc[-1]/p[l]-1)*100),int(l),round((p.iloc[-1]/p.tail(252).max()-1)*100),round((q.iloc[-1]/r100.iloc[-1]-1)*100)])
    return pd.DataFrame(o,columns='g name now 2wk 1mo 2mo onsince r5 r21 r63 r126 r250 fromlow lowday offhigh vs100'.split())
if __name__=='__main__':
    pd.set_option('display.width',260); VG=vote(rG,'g'); print(VG.index[-3:].tolist()); t=table(rG,VG,lambda g:' '.join(G[g][:9])+f' ({len(G[g])})'); t['ch']=t.now-t['1mo']; print(t.sort_values(['now','r63'],ascending=False).head(24).to_string(index=False)); print('\nNEWLY RISING'); print(t[(t['now']>=.1)&(t['1mo']<.3)].sort_values('now',ascending=False).to_string(index=False)); print('\nFAST 1-MONTH but vote low'); print(t[t.now<.3].sort_values('r21',ascending=False).head(12).to_string(index=False))
    pickle.dump((G,rG,VG,t),open('/tmp/nx.pkl','wb'))
    VE=vote(rE[[c0 for c0 in rE if c0 not in('SPY',)]],'e'); te=table(rE[VE.columns],VE,lambda g:g); print('\nETFs'); print(te.sort_values(['now','r63'],ascending=False).head(45).drop(columns='name').to_string(index=False)); pickle.dump((VE,te),open('/tmp/nxe.pkl','wb'))
    Kc=K.copy(); VK=vote(Kc,'k'); print('\nCATS'); print(table(Kc,VK,lambda g:'').sort_values('now',ascending=False).to_string(index=False))
