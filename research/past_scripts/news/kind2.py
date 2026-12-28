from day import *
import warnings; warnings.filterwarnings('ignore')
F_='/home/claude/news/K3.npy'; KS='TCM'
def loadk():
    try: return np.load(F_,mmap_mode='r')
    except Exception: pass
    A=np.zeros((3,len(dd0),130,len(outs)),np.float32); ti={t:i for i,t in enumerate(TN)}; oi={o:i for i,o in enumerate(outs)}; fs=sorted(glob.glob('/home/claude/news/k3_*.pkl')); assert len(fs)==13
    for f_ in fs:
        for (d,k,c,o),v in pickle.load(open(f_,'rb')).items():
            q=pos.get(f'{d[:4]}-{d[4:6]}-{d[6:]}')
            if q is not None: A[KS.index(c),q,ti[k],oi[o]]+=v
    np.save(F_,A); return A
Q=loadk(); NAME={'T':'trend headline','C':'company headline','M':'name drop only'}
if __name__=='__main__':
    print('stories 2018-26',{NAME[k]:int(Q[i].sum()) for i,k in enumerate(KS)})
    for n in('Memory chips','Firewalls','Quantum computers','Regional banks'): print(n,{NAME[k]:int(np.asarray(Q[i])[2922:,TN.index(n)].sum()) for i,k in enumerate(KS)},'(2026)')
    # A. 130 trends by month since 2020: returns of today's member stocks, news of the month against the year before
    px,L,spy,O,MV=pickle.load(open('/home/claude/own/o.pkl','rb')); idx=px.index; tk=pd.read_csv('/home/claude/ai-fund-tracker/data/sec_funds/stocks.csv.xz').set_index('ticker').k; tl=pd.read_csv('/home/claude/ai-fund-tracker/data/labels/trend_stocks.csv'); tl['s']=tl.ticker.astype(str).str.replace(r' (US|UQ|UN|UW)$','',regex=True)
    kk={}; 
    for t,g in tl[tl.trend!='Other'].groupby('trend'): kk[t]=[k for k in {str(v) for s in g.s if s in tk.index for v in np.atleast_1d(tk.loc[s])} if k in L.columns]
    r=pd.DataFrame({t:(np.exp(L[k])-1).mean(axis=1) for t,k in kk.items() if len(k)>=3})[lambda d:[t for t in TN if t in d.columns]]; ex=np.log1p(r).sub(spy,axis=0).fillna(0).cumsum(); js=[TN.index(t) for t in r.columns]; print('trends with old prices',r.shape)
    mm=np.array([(d.year-2018)*12+d.month-1 for d in dd0]); NM=np.zeros((108,len(outs))); np.add.at(NM,mm,ND); t0=21
    HS={h:(ex.shift(-h)-ex) for h in(1,3,6)}; 
    for h in HS: HS[h].iloc[-h:]=np.nan
    b6=ex-ex.shift(6); b3=ex-ex.shift(3); b12=ex-ex.shift(12)
    def ln(lab,m,ref):
        o=f'  {lab:34s} n{int(m.loc["2020-04":].sum().sum()):5d}'
        for h in(1,3,6):
            d=(HS[h].where(m).loc['2020-04':].mean(axis=1)-HS[h].where(ref).loc['2020-04':].mean(axis=1)).dropna()*100; o+=f' | {h}mo {d.mean():+5.1f} t{d.mean()/d.std()*np.sqrt(len(d)/h):4.1f}'
        print(o)
    SM={}
    for i,k in enumerate(KS):
        C=np.zeros((108,130,len(outs)),np.float32); np.add.at(C,mm,np.asarray(Q[i])); 
        for s in('all','big'):
            R,a,e=spike(C,NM,1,12,k=2.,sel=S[s]); f_=lambda x:pd.DataFrame(x[t0:t0+len(idx)][:,js],index=idx,columns=r.columns); SM[k,s]=(f_(R),f_(a),f_(e))
    b1=ex-ex.shift(1); z=lambda X_:X_.rank(axis=1,pct=True)-.5
    def fm(cols,h,flt=None):
        B=[];T_=[]
        for m in idx[6:-h]:
            y=HS[h].loc[m]; X_=pd.concat([c.loc[m] for c in cols],axis=1); ok=X_.notna().all(axis=1)&y.notna()
            if ok.sum()<40: continue
            A_=np.column_stack([np.ones(ok.sum()),X_[ok].values]); B.append(np.linalg.lstsq(A_,y[ok].values,rcond=None)[0][1:]); T_.append(m)
        B=pd.DataFrame(B,index=T_)*100; return B
    for k in KS:
        for s in('all','big'):
            R,a_,e=SM[k,s]; r_=z(R.where(e>=2))
            for h in(1,3):
                b0=fm([r_],h)[0]; b2=fm([r_,z(b1),z(b6)],h)[0]; yr=b2.groupby(b2.index.year).mean().round(1).tolist()
                print(f'{NAME[k]} ({s}) next {h}mo: loudest minus quietest {b0.mean():+.1f} t{b0.mean()/b0.std()*np.sqrt(len(b0)/h):.1f}; after removing price moves {b2.mean():+.1f} t{b2.mean()/b2.std()*np.sqrt(len(b2)/h):.1f}; by year',yr)
    r_=z(SM['M','all'][0].where(SM['M','all'][2]>=2)); rng=np.random.default_rng(0); real=fm([r_,z(b1),z(b6)],1)[0]; real=real.mean()/real.std()*np.sqrt(len(real)); 
    print('name drops t',real.round(2),'; chance the best of 3 kinds x 2 outlet sets looks this good by luck: about %.0f%%'%((np.abs(rng.standard_normal((20000,6))).max(1)>=abs(real)).mean()*100))
    sys.exit()
    for lab,ref in {'every trend':b6.notna()&(b6>-9),'winners (15+ ahead in 6mo)':b6>.14,'just starting (1-10 ahead in 3mo, behind over 12)':(b3>.01)&(b3<.1)&(b12<0)}.items():
        print('\n## MONTHLY 2020-26,',lab,'; next 1/3/6 mo vs SPY',[round(HS[h].where(ref).loc['2020-04':].stack().mean()*100,1) for h in(1,3,6)])
        for s in('all','big'):
            for k in KS:
                R,a,e=SM[k,s]; cov=e>=2; ln(f'{NAME[k]} loud 1.5x+ ({s})',ref&cov&(R>=1.5),ref); ln(f'{NAME[k]} quiet <.7x ({s})',ref&cov&(R<.7),ref)
        R1,_,e1=SM['T','all']; R2,_,e2=SM['C','all']; R3,_,e3=SM['M','all']; ln('trend loud, company not',ref&(e1>=2)&(R1>=1.5)&(R2<1.2),ref); ln('company loud, trend not',ref&(e2>=2)&(R2>=1.5)&(R1<1.2),ref); ln('drops loud, headlines not',ref&(e3>=2)&(R3>=1.3)&(R1<1.2)&(R2<1.2),ref); ln('all three loud',ref&(R1>=1.3)&(R2>=1.3)&(R3>=1.3),ref)
    # B. the account, exits and buys by kind
    st=list(range(START0,START0+190,10)); av=lambda r_=None,b_=None:np.mean([sim(r_,s,buy_ok=b_)['ret'] for s in st])*100
    print('\n## ACCOUNT since Jul 2025, avg of 19 starts: cap30 %.0f, no cap %.0f'%(av(cap(.3)),av(None)))
    for i,k in enumerate(KS):
        for w in(7,30):
            R,a,e=(x[ix][:,order] for x in spike(np.asarray(Q[i]),ND,w,252,k=3.)); ok=(e>=2)|(a>=6); o=[]
            for x in(1.5,2,3):
                for af in(0,.3): o.append(av(lambda I,j,G,P,A_:'n' if G>=af and ok[I,j] and R[I,j]>=x else None))
            print(f'{NAME[k]:17s} {w}d | sell when loud 1.5x/2x/3x (any gain, only once up 30%):',np.round(o).astype(int).tolist(),'| no cap, buy only quiet <1.2x: %.0f, buy only loud 1.2x+: %.0f'%(av(None,lambda I,j:R[I,j]<1.2),av(None,lambda I,j:R[I,j]>=1.2)))
