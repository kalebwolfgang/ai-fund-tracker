import pickle,numpy as np,pandas as pd,warnings,sys,time; warnings.filterwarnings('ignore'); sys.path[:0]=['/home/claude/ai-fund-tracker','/home/claude/news']
from collector import trends as T; from scipy.cluster.hierarchy import linkage,fcluster; from scipy.spatial.distance import squareform
cal,sy,C,H,V,R=pickle.load(open('px.pkl','rb')); si={s:i for i,s in enumerate(sy)}; n=len(cal); ok=pickle.load(open('match.pkl','rb')); cd=pd.DatetimeIndex(cal)
px,L,spy_,O,MV=pickle.load(open('/home/claude/own/o.pkl','rb')); own=O['theme']; Z=pickle.load(open('/home/claude/news/agg.pkl','rb')); canon=Z['canon']; ei={e:i for i,e in enumerate(Z['ents'])}
spy=np.nan_to_num(R[:,si['SPY']]); W=520; HB=330
mem=[];g0=[];gv=[]; qs=[i for i in range(1,n) if cal[i][:7]!=cal[i-1][:7] and cal[i][5:7] in('01','04','07','10') and cal[i]>='2020-01']
dv=C*V
def groups(q,k_per=12):
    p=pd.Period(cal[q][:7],'M')-2; p=max(min(p,own.index[-1]),own.index[2]); ks=[k for k in ok if own.at[p,k]>=1]; seen={}; 
    for k in ks: seen.setdefault(ok[k],k)
    s=[t for t in seen if t in si]; ix=np.array([si[t] for t in s]); a=R[q-252:q,ix]; good=(np.isfinite(a).sum(0)>=240)&(np.nan_to_num(C[q-1,ix])>5)&(np.nanmedian(np.nan_to_num(dv[q-60:q,ix]),0)>2e6)
    ix=ix[good]; s=[x for x,g in zip(s,good) if g]; a=np.nan_to_num(np.clip(a[:,good],-.15,.15)-spy[q-252:q,None]); z=(a-a.mean(0))/(a.std(0)+1e-9); c=z.T@z/len(z); d=np.sqrt(np.clip((1-c)/2,0,1)); np.fill_diagonal(d,0)
    lab=fcluster(linkage(squareform(d,checks=False),'ward'),max(20,min(110,len(ix)//k_per)),'maxclust'); return [(ix[lab==g],[seen[s[i]] for i in np.where(lab==g)[0]]) for g in np.unique(lab) if (lab==g).sum()>=4],len(ix)
# daily news as cumulative sums per entity, outlet gaps handled as before
nd=np.load('nd.npy'); ND=Z['ND'].astype(float); cN=np.concatenate([np.zeros((1,ND.shape[1])),ND.cumsum(0)]); days=Z['days']; nday=np.searchsorted(days.values,cd.values,side='right')  # stories through that calendar day
nd=nd[np.argsort(nd[:,1],kind='stable')]; es=np.searchsorted(nd[:,1],np.arange(len(ei)+1))
def newsfor(ks,t_idx):
    """group's cumulative daily counts by outlet for headline and drop"""
    A=np.zeros((2,len(days)+1,ND.shape[1]))
    for e in {ei[canon['K:'+k]] for k in ks if 'K:'+k in canon}:
        r=nd[es[e]:es[e+1]]; np.add.at(A[0],(r[:,0]+1,r[:,2]),r[:,3]); np.add.at(A[1],(r[:,0]+1,r[:,2]),r[:,4])
    return A.cumsum(1)
def ratio(cum,t,w,b,k):
    hi=nday[t]; lo=hi-w; b0=np.maximum(lo-b,0); nb=(cN[lo]-cN[b0])/np.maximum(lo-b0,1)[:,None]; nw=(cN[hi]-cN[lo])/w; good=(nw>.15*nb)&(nb>.15*nw)&(nb>0)
    a=((cum[hi]-cum[lo])*good).sum(1); e=((cum[lo]-cum[b0])*good*(nw*w)/np.maximum(nb*np.maximum(lo-b0,1)[:,None],1e-9)).sum(1); return (a+k)/(e+k),e
own_m=np.array([pd.Period(c[:7],'M').ordinal for c in cal]); oi0=own.index[0].ordinal
net=(MV['n_new']+MV['n_up']-MV['n_down']-MV['n_out']); hold=O['theme']; hall=O['active']
back=lambda x,k:np.concatenate([np.full((k,)+x.shape[1:],np.nan),x[:-k]])
def mean(x,k): return T._mean(x,k)
if __name__=='__main__':
    FN='score fits l5 l10 l21 l63 l126 l252 g50 g100 g200 p50 p100 p200 swing rank63 rank126 slow macd macdh crossneg hi252 off63 vol21 volr smooth acc br50 brspy brhi disp medlead top1 dvr upv hr7 hr30 dr7 dr30 he de net hgr nact size'.split()
    G=[];F=[]; t0=time.time(); vint=[]
    for v,q in enumerate(qs):
        gs,nu=groups(q); a=max(0,q-HB); b=min(n,q+W); m=len(gs); N=b-a
        r=np.zeros((N,m)); f={k:np.full((N,m),np.nan,np.float32) for k in FN}
        rs=[np.clip(R[a:b,ix],-.5,1) for ix,_ in gs]
        for j,x in enumerate(rs): c=np.isfinite(x).sum(1); r[:,j]=np.where(c>0,np.nansum(x,1)/np.maximum(c,1),0)
        sp=spy[a:b]; r[0]=0; sp0=sp.copy(); sp0[0]=0; s,fit,_=T.score(r,sp0); f['score'][:]=s; f['fits'][:]=fit
        ld=np.cumsum(np.log1p(r)-np.log1p(sp0)[:,None],0); lp=np.cumsum(np.log1p(r),0); ln,pr=np.exp(ld),np.exp(lp)
        for k in(5,10,21,63,126,252): f[f'l{k}'][:]=ld-back(ld,k)
        for k in(50,100,200): f[f'g{k}'][:]=ln/mean(ln,k)-1; f[f'p{k}'][:]=pr/mean(pr,k)-1
        dl=np.diff(ld,axis=0,prepend=0); sd=T._spread(dl,126,100); f['swing'][:]=f['l126']/(sd*126**.5); f['vol21'][:]=T._spread(np.diff(lp,axis=0,prepend=0),21,21); f['volr'][:]=f['vol21']/T._spread(np.diff(lp,axis=0,prepend=0),126,100)
        rk=lambda x:pd.DataFrame(x).rank(axis=1,pct=True).values; f['rank63'][:]=rk(f['l63']); f['rank126'][:]=rk(f['l126'])
        f['slow'][:]=(T._ema(ln,60)-T._ema(ln,130))/ln; md=T._ema(pr,12)-T._ema(pr,26); sg=T._ema(md,9); f['macd'][:]=md/pr; f['macdh'][:]=(md-sg)/pr
        up=(md>sg)&(back(md-sg,1)<=0)&(md<0); f['crossneg'][:]=pd.DataFrame(up.astype(float)).rolling(10,min_periods=1).max().values
        mx=pd.DataFrame(ln).rolling(252,min_periods=126).max().values; f['hi252'][:]=ln/mx-1; f['off63'][:]=pr/pd.DataFrame(pr).rolling(63,min_periods=40).max().values-1
        f['smooth'][:]=pd.DataFrame((dl>0).astype(float)).rolling(63).mean().values; f['acc'][:]=f['l21']-f['l63']/3
        for j,(ix,ks) in enumerate(gs):
            x=np.nan_to_num(rs[j]); w=np.cumsum(np.log1p(x),0); wl=np.exp(w); al=np.isfinite(C[a:b,ix]); cnt=np.maximum(al.sum(1),1)
            f['br50'][:,j]=((wl>mean(wl,50))&al).sum(1)/cnt; w21=w-back(w,21)-(np.cumsum(np.log1p(sp0))-back(np.cumsum(np.log1p(sp0)),21))[:,None]; f['brspy'][:,j]=((w21>0)&al).sum(1)/cnt
            hh=pd.DataFrame(wl).rolling(126,min_periods=100).max().values; f['brhi'][:,j]=((wl>hh*.97)&al).sum(1)/cnt; w63=w-back(w,63); f['disp'][:,j]=np.std(w63,1); f['medlead'][:,j]=np.median(w63,1)-(np.cumsum(np.log1p(sp0))-back(np.cumsum(np.log1p(sp0)),63)); 
            f['top1'][:,j]=np.max(w63,1)-np.median(w63,1)
            y=np.nan_to_num(dv[a:b,ix]); y=y/np.maximum(np.median(y[:HB],0),1); y=np.clip(y,0,10); y1=pd.DataFrame(y.mean(1)).rolling(21).mean().values[:,0]; y2=pd.DataFrame(y.mean(1)).rolling(126,min_periods=100).mean().values[:,0]; f['dvr'][:,j]=y1/y2
            uv=(y*(x>0)).mean(1); f['upv'][:,j]=pd.Series(uv).rolling(21).sum().values/pd.Series(y.mean(1)).rolling(21).sum().values
            A=newsfor(ks,None); tt=np.arange(q-1,b); 
            for nm,c,w_,k in(('hr7',0,7,2),('hr30',0,30,3),('dr7',1,7,3),('dr30',1,30,5)):
                z,e=ratio(A[c],tt,w_,252,k); f[nm][tt-a,j]=np.where(e>=1,z,1); 
                if w_==30: f['he' if c==0 else 'de'][tt-a,j]=e
            mo=np.clip(own_m[a:b]-3-oi0,0,len(own)-1); hs=hold[ks].values.sum(1); ns=net[ks].values.sum(1); f['net'][:,j]=(ns/np.maximum(hs,1))[mo]; f['hgr'][:,j]=(hs/np.maximum(np.roll(hs,3),1))[mo]-1; f['nact'][:,j]=hall[ks].values.mean(1)[mo]; f['size'][:,j]=len(ix)
        for j,(ix,ks) in enumerate(gs): G.append((v,q,ix))
        o=np.full((len(FN),m,W),np.nan,np.float32); e=b-(q-1); e=min(e,W)
        for i,k in enumerate(FN): o[i,:,:e]=f[k][q-1-a:q-1-a+e].T
        F.append(o); vint.append(q); print(v,cal[q],'stocks',nu,'groups',m,round(time.time()-t0),flush=True)
    F=np.concatenate(F,1); print(F.shape); np.save('F.npy',F); pickle.dump((FN,G,vint),open('G.pkl','wb'))
