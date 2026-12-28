import pickle,numpy as np,pandas as pd
B=pickle.load(open('/tmp/swb.pkl','rb')); I=sorted([x for x in B if x[0]=='IND'],key=lambda x:x[1])
X=pd.concat([x[3].iloc[x[2]:] for x in I]); M=pd.concat([x[4].iloc[x[2]:] for x in I]); V=pd.concat([x[5].iloc[x[2]:] for x in I]); X=X[~X.index.duplicated()]; M=M[~M.index.duplicated()]; V=V[~V.index.duplicated()]
print(X.shape,X.index[0],X.index[-1])
def panel(X,M):
    P=(1+X.fillna(0)).cumprod(); L=np.log1p(X.fillna(0)).cumsum().sub(np.log1p(M).cumsum(),axis=0); ln=np.exp(L); fit=(P>P.rolling(100).mean())&(ln>ln.rolling(50).mean()); return P.values,fit.values,(L-L.shift(63)).values
def run(X,M,V,rule,spots=8,c=.0015,s0=130,s1=None,news=None):
    P,F,ld=panel(X,M); v=V.values; ok=X.notna().values; mk=(1+M).cumprod().values; n=len(P); s1=s1 or n-1; cash=np.full(spots,1.); at=np.full(spots,s0); top=[-1]*spots; pk=np.zeros(spots); last={}; path=[]; pend=[]; tr=[]
    g=lambda k,t:P[t,top[k]]/P[at[k],top[k]] if top[k]>=0 else mk[t]/mk[at[k]]
    for i in range(s0,s1+1):
        for a,j,k in pend:
            if a: G=g(k,i); tr.append((j,at[k],i,G-1,mk[i]/mk[at[k]]-1)); cash[k]*=G*(1-c); top[k]=-1; at[k]=i; last[j]=i
        for a,j,k in pend:
            if not a:
                e=[q for q in range(spots) if top[q]<0]
                if e: q=e[0]; cash[q]*=g(q,i)*(1-c); top[q]=j; at[q]=i; pk[q]=0
        pend=[]; path.append(sum(cash[k]*g(k,i) for k in range(spots)))
        held=set(); sold=set()
        for k in range(spots):
            j=top[k]
            if j<0: continue
            G=g(k,i)-1; pk[k]=max(pk[k],G)
            if not v[i,j]>=.4-1e-9 or rule(G,pk[k],i-at[k],i,j): pend.append((1,j,k)); sold.add(j)
            else: held.add(j)
        for j in np.argsort(-np.nan_to_num(v[i])*1000-np.nan_to_num(ld[i])):
            if len(held)>=spots or not v[i,j]>=.6-1e-9: break
            if F[i,j] and ok[i,j] and j not in held and j not in sold and i-last.get(j,-99)>=5: pend.append((0,j,None)); held.add(j)
    p=np.array(path); return p,mk[s0:s1+1]/mk[s0],tr
R={'cap20':lambda G,P,d,i,j:G>=.2,'cap30':lambda G,P,d,i,j:G>=.3,'cap50':lambda G,P,d,i,j:G>=.5,'cap100':lambda G,P,d,i,j:G>=1,'none':lambda G,P,d,i,j:False,'trail15 after30':lambda G,P,d,i,j:P>=.3 and 1+G<(1+P)*.85,'trail10':lambda G,P,d,i,j:1+G<(1+P)*.9,'trail15':lambda G,P,d,i,j:1+G<(1+P)*.85}
if __name__=='__main__':
    yr=lambda p,m:(p[-1]**(252/len(p))/m[-1]**(252/len(m))-1)*100
    for k,r in R.items():
        p,m,tr=run(X,M,V,r); p=p/p[0]; t=np.array([x[3] for x in tr]); ix=np.array(X.index[130:130+len(p)]); e=[]
        for a,b in((1930,1950),(1950,1970),(1970,1990),(1990,2010),(2010,2027)):
            q=np.where((ix>=a*10000)&(ix<b*10000))[0]; e.append(round(((p[q[-1]]/p[q[0]])/(m[q[-1]]/m[q[0]]))**(252/len(q))*100-100,1))
        print(f'IND {k:16s} ahead of market/yr %.2f'%yr(p,m),'worst drop %.0f'%((p/np.maximum.accumulate(p)-1).min()*100),'by 20yr',e,'trades',len(tr),'won>30%%: %d'%(t>.3).sum())
    # what happens next after a holding is first up 30%: industries, and groups from S&P and Nasdaq stocks, no hindsight
    for lab,kinds in(('IND',None),('SP',1),('NQ',1)):
        z=[]
        beds=[(0,0,130,X,M,V)] if lab=='IND' else [x for x in B if x[0]==lab]
        for bd in beds:
            x,m,v=bd[3],bd[4],bd[5]; P,F,ld=panel(x,m); mk=(1+m).cumprod().values; vv=v.values; s=max(bd[2],100)
            for j in range(x.shape[1]):
                on=-1; hit=False
                for i in range(s,len(P)-1):
                    if on<0 and vv[i,j]>=.6 and F[i,j]: on=i+1; hit=False
                    elif on>0 and not vv[i,j]>=.4: on=-1
                    elif on>0 and not hit and i>on and P[i,j]/P[on,j]>=1.3:
                        hit=True; f=[(P[min(i+1+h,len(P)-1),j]/P[i+1,j]-mk[min(i+1+h,len(P)-1)]/mk[i+1]) if i+1+h<len(P) else np.nan for h in(21,63,126)]; z.append([x.index[i]]+f)
        z=pd.DataFrame(z,columns='d f21 f63 f126'.split()); print(lab,'after first +30%: n',len(z),'next 1/3/6mo vs market',(z[['f21','f63','f126']].mean()*100).round(1).tolist(),'beat',(z[['f21','f63','f126']].apply(lambda s:(s.dropna()>0).mean())*100).round(0).tolist())
