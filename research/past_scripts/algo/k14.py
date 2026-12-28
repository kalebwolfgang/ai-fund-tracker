from k13 import *
FN,GG,vint=pickle.load(open('G.pkl','rb')); ixs=np.load('sml_base.npz')['ix']; jo={x:j for j,x in enumerate(ixs)}; q0=np.array(vint)-1; mU=U.shape[1]
gid=np.full((len(vint),mU),-1); mem=[]
for g,(v,q,m) in enumerate(GG): gid[v,[jo[x] for x in m if x in jo]]=g
vd=np.clip(np.searchsorted(q0,np.arange(n),side='right')-1,0,None)          # which quarter's groups are in force
from scipy.cluster.hierarchy import linkage,fcluster
def trend_port(a,b,K=7,L=3,step=21,off=0,cost=.0015,scale=.10,gkeep=.75,breadth=0.,news=.5,own=True,area=2,rank='both',gpow=1.):
    w=np.zeros(mU); out=np.empty(b-a+1); out[0]=1; v=1.; s_=1.; hg=set(); hold=[]
    for t in range(a,b):
        g=(w*r[t+1]).sum()+s_*spr[t+1]; v*=1+g; w=w*(1+r[t+1])/(1+g); s_=s_*(1+spr[t+1])/(1+g)
        if (t-a-off)%step==0 and t-a>=off:
            gi=gid[vd[t]]; ok=U[t]&(gi>=0); G_=np.unique(gi[ok]); sc={}
            for g_ in G_:
                m=np.where(ok&(gi==g_))[0]
                if len(m)>=4: sc[g_]=(SIG[t,m].mean(),(SIG[t,m]>0).mean(),(NEW[t,m]).mean(),m)
            gs=list(sc); x=pd.Series([sc[i][0] for i in gs]).rank(pct=True).values+gpow*0; br=np.array([sc[i][1] for i in gs])
            # broader areas: groups whose stocks move together
            ew=np.array([r[t-125:t+1,sc[i][3]].mean(1)-spr[t-125:t+1] for i in gs]); z=(ew-ew.mean(1,keepdims=True))/(ew.std(1,keepdims=True)+1e-9); c=np.clip(z@z.T/z.shape[1],-1,1); d=np.sqrt((1-c)/2); np.fill_diagonal(d,0); ar=fcluster(linkage(squareform(d,checks=False),'ward'),12,'maxclust')
            arb={k_:np.mean(br[ar==k_]) for k_ in set(ar)}; o=np.argsort(-x); pick=[]; cn={}
            for i in o:
                if len(pick)>=K or x[i]<.8: break
                if br[i]<breadth and breadth>0 or (breadth<0 and arb[ar[i]]<-breadth): continue
                if cn.get(ar[i],0)<area: cn[ar[i]]=cn.get(ar[i],0)+1; pick.append(i)
            k=[]
            for i in pick:
                m=sc[gs[i]][3]; s=SIG[t,m]*(rank!='news')+news*NEW[t,m]+np.where(np.array([own and fa[t,j]<0 for j in m]),-1,0)+.15*np.isin(m,hold); k+=list(m[np.argsort(-s)[:L]])
            hold=k=list(dict.fromkeys(k)); h=np.array(k,int); nw=np.zeros(mU); e=0
            if len(h): xx=r[t-62:t+1,h].mean(1)-spr[t-62:t+1]; e=min(1.,scale/(xx.std()*252**.5+1e-9)) if scale else 1.; e*=min(1,len(pick)/K); nw[h]=e/len(h)
            v*=1-cost*(np.abs(nw-w).sum()+abs(1-e-s_)); w=nw; s_=1-e
        out[t+1-a]=v
    return out
tp=lambda T,offs=(0,5,10,15),**o: np.mean([trend_port(*T,off=s,**o) for s in offs],0)
if __name__=='__main__':
    rep('RULE',lambda T:many_('old',T)); print('- strongest trends first, then their leaders')
    for K,L in((5,3),(7,3),(10,2),(10,3),(7,99)): rep(f'{K} trends, {L if L<99 else "all"} stocks each',lambda T:tp(T,K=K,L=L))
    for o,nm in((dict(breadth=.6),'only trends where 60% of stocks are strong'),(dict(breadth=-.5),'no loners (area half strong)'),(dict(breadth=-.6),'no loners (area 60% strong)'),(dict(news=0),'without news'),(dict(news=1.),'more news'),(dict(own=False),'any owner'),(dict(scale=None),'no shrinking'),(dict(area=1),'1 trend per area'),(dict(area=4),'4 trends per area'),(dict(rank='news'),'leaders by news only')): rep('7 x 3, '+nm,lambda T:tp(T,**o))
    print('- half rule, half trends'); rep('half and half',lambda T:rebal([many_('old',T),tp(T)],[.5,.5])); rep('half rule, half no-loner trends',lambda T:rebal([many_('old',T),tp(T,breadth=-.5)],[.5,.5]))
    print('- which stocks are allowed'); ADV=f_('adv')
    for nm,bad in(('biggest half by trading',ADV<0),('biggest quarter',ADV<.25),('biggest tenth',ADV<.4),('not the biggest tenth',ADV>.4)): QQQ_['u']=rk(no(BASE,~many|bad)); clus.cache_clear(); rep('rule, '+nm,lambda T:many_('u',T)); 
    clus.cache_clear()
