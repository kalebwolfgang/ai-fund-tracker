exec(open('/home/claude/an/sf2.py').read().split("if __name__")[0]); fw0=fwd
def fwd(H): return fw0(H).clip(-.95,3)
print('=== WELL OWNED + NEW BUYERS: cutoffs. extra %/month over average stock, hold 3mo: all, t, to22, from23, vs SPY, n')
rh=rk(a['holders'])
for own in(.5,.6,.7,.8,.9):
    for nb in(.7,.8,.9,.95): v=show('',(rk(new)>nb)&(rh>own)); print(own,nb,v[3:5],v[7:11],end=' | ')
    print()
rho=lambda own:(rh>own); newin=new.where(ok&(rh>.6)).rank(axis=1,pct=True); print('ranked inside the widely owned group:'); 
for lo,hi in((0,.1),(.1,.3),(.3,.7),(.7,.9),(.9,1)): print(lo,hi,show('',(newin>lo)&(newin<=hi))[1:])
print('widely owned, any:',show('',rh>.6)[1:]); p12=rk(pastret[12]); p3=rk(pastret[3])
for lab,m in {'+ already a 12mo leader (top 30%)':p12>.7,'+ not a leader':p12<=.7,'+ price quiet last 3mo':(p3>.3)&(p3<.7),'+ price hot last 3mo':p3>=.7,'+ price weak last 3mo':p3<=.3,'+ index funds not adding':rk(ihold)<.5,'+ few sold out':rk(a['n_out']/a['holders'])<.5}.items(): print(f'{lab:36s}',show('',(newin>.8)&m)[1:])
e,x,n=port(newin>.9,3); y=pd.DataFrame({'extra':e/3*100,'spy':x/3*100}); y['yr']=y.index.str[:4]; print(y.groupby('yr').mean().round(2).T.to_string())
f=fwd(1); q=(newin>.9)&ok; ret=f.where(q).mean(axis=1).dropna(); b=f.where(ok).mean(axis=1).reindex(ret.index); s_=(spy.shift(-1)/spy-1).reindex(ret.index); c=lambda v:((1+v).prod()**(12/len(v))-1)*100; dd=lambda v:(((1+v).cumprod()/(1+v).cumprod().cummax()).min()-1)*100; print('rebalanced monthly: rule %.1f%%/yr drop %.0f | average stock %.1f | SPY %.1f drop %.0f | months %d turnover/mo %.0f%%'%(c(ret-.001),dd(ret),c(b),c(s_),dd(s_),len(ret),100*np.mean([1-len(set(q.columns[q.iloc[i]])&set(q.columns[q.iloc[i-1]]))/max(q.iloc[i].sum(),1) for i in range(12,len(q)-2)])))
i=[m for m in M if q.loc[m].any()][-1]; print('latest',i,[ (st.ticker.get(k),st.name.get(k)[:22],round(float(new.loc[i,k]),2)) for k in new.loc[i][q.loc[i]].sort_values(ascending=False).index[:15]])
print('\n=== AREAS'); ar=rd('areas'); mem=rd('members'); areas=sorted(ar.area.unique())
g=lambda kind,c:ar[ar.kind==kind].pivot(index='mon',columns='area',values=c).reindex(M)
# area return: what its topic funds held in the quarter before, by weight, US-traded stocks
qt=[f"{m[:4]}Q{(int(m[5:])-1)//3+1}" for m in M]; prevq=lambda s:(f"{int(s[:4])-1}Q4" if s[-1]=='1' else s[:-1]+str(int(s[-1])-1)); X=A.ffill(); r1=(X.shift(-1)/X-1).clip(-.95,3); AR={}
for ar_ in areas:
    z=mem[(mem.area==ar_)&(mem.of>=2)]; w={q_:d.set_index('k').w for q_,d in z.groupby('qt')}; o=[]
    for m_,q_ in zip(M,qt):
        ww=w.get(prevq(q_)); 
        if ww is None: o.append(np.nan); continue
        ww=ww[ww.index.isin(A.columns)]; rr=r1.loc[m_,ww.index]; okk=rr.notna()&A.loc[m_,ww.index].notna(); o.append((rr[okk]*ww[okk]).sum()/ww[okk].sum() if okk.sum()>=8 else np.nan)
    AR[ar_]=o
AR=pd.DataFrame(AR,index=M); print('areas',AR.notna().sum().min(),AR.shape, 'mean monthly %.2f SPY %.2f'%(AR.mean(axis=1).mean()*100,(spy.shift(-1)/spy-1).mean()*100))
IDX=(1+AR.shift(1).fillna(0)).cumprod()   # level at month end
af,ao,aw,own_,ap=[g('active',c).rolling(3,min_periods=3).sum() for c in('f_in','f_out','own_it','own_it','pts')]; af2,ao2=[g('active',c).rolling(3,min_periods=3).sum() for c in('f_in2','f_out2')]; aw=g('active','avg_weight').rolling(3,min_periods=3).mean(); rep=rd('reports').query("kind=='active'").set_index('mon').reports.reindex(M).rolling(3,min_periods=3).sum()
net_=(af-ao)/own_; big=(af2-ao2)/own_; pt=ap/own_; share=own_.div(rep,axis=0); cr=share/share.shift(3)-1; cr12=share/share.shift(12)-1; ti=(g('topic','f_in')-g('topic','f_out')).rolling(3).sum()/g('topic','own_it').rolling(3).sum(); pa={k:IDX/IDX.shift(k)-1 for k in(3,6,12)}; dw=aw/aw.shift(3)-1-(pa[3].sub(pa[3].mean(axis=1),axis=0))
def at(score,lab,K=5,mask=None,exp=None):
    o=[lab]; h=[np.nan]*3
    for H in(1,3,6):
        f=np.exp(np.log1p(AR).rolling(H).sum().shift(-H+1))-1; s=score.where(f.notna()); 
        if mask is not None: s=s.where(mask)
        R=s.rank(axis=1,ascending=False,method='first'); e=(f.where(R<=K).mean(axis=1)-f.mean(axis=1))[(s.notna().sum(axis=1)>=K)].dropna(); xs=f.where(R<=K).mean(axis=1).reindex(e.index)-(spy.shift(-H)/spy-1).reindex(e.index)
        o+=[round(e.mean()*100/H,2),round(e.mean()/e.std()*np.sqrt(len(e)/H),1)] if len(e)>12 else [np.nan]*2
        if H==3: h=[round(e[e.index<'2023'].mean()*100/H,2),round(e[e.index>='2023'].mean()*100/H,2),round(xs.mean()*100/H,2)]
    return o+h
z=lambda X:X.sub(X.mean(axis=1),axis=0).div(X.std(axis=1),axis=0)
T={'more managers adding than cutting':net_,'... fewest (most cutting)':-net_,'big adds minus big cuts':big,'total points moved in':pt,'more funds own the area than 3mo ago':cr,'more funds own it than a year ago':cr12,'net adding, rising 2 quarters running':net_.where((net_>net_.shift(3))&(net_.shift(3)>net_.shift(6))),'net adding, improving most':net_-net_.shift(3),'topic funds adding':ti,'3mo price leaders':pa[3],'6mo price leaders':pa[6],'12mo price leaders':pa[12],'managers adding + 6mo leader':z(net_)+z(pa[6]),'more funds own it + 6mo leader':z(cr)+z(pa[6]),'more funds + adding + 12mo leader':z(cr)+z(net_)+z(pa[12]),'managers adding, price lagging':z(net_)-z(pa[6]),'price leader, managers cutting':z(pa[6])-z(net_)}
print(pd.DataFrame([at(v,k) for k,v in T.items()],columns='top 5 areas by|1mo|t|3mo|t|6mo|t|to22|from23|vsSPY'.split('|')).to_string(index=False)); pickle.dump((AR,IDX,net_,cr,pa,A,new,newin,ok,rh),open('/tmp/ar.pkl','wb'))
i=net_.dropna(how='all').index[-1]; print('latest',i,'most managers adding',(net_.loc[i].sort_values(ascending=False).head(6)*100).round(1).to_dict(),'| most new owners in a year',(cr12.loc[i].sort_values(ascending=False).head(6)*100).round(0).to_dict())
for q_ in('Cybersecurity','Semiconductors','Nuclear and uranium','Space, defense and aerospace'): print(q_,'net adding % by quarter',(net_[q_].iloc[5::3]*100).round(0).tolist(),'\n   index',IDX[q_].iloc[5::3].round(2).tolist())
