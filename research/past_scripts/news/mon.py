from base import *
import warnings; warnings.filterwarnings('ignore')
px,L,spy,O,MV=pickle.load(open('/home/claude/own/o.pkl','rb')); idx=px.index; ents=Z['ents']; canon=Z['canon']; ei={e:i for i,e in enumerate(ents)}
NM=np.zeros((108,len(outs))); mm=np.array([(d.year-2018)*12+d.month-1 for d in days]); np.add.at(NM,mm,ND)
t0=(2019-2018)*12+9; K=[k for k in px.columns if 'K:'+k in canon]; J=np.array([ei[canon['K:'+k]] for k in K])
def nm(sel,w,b,C='HM'):
    r,a,e=spike(Z[C],NM,w,b,k=1.,sel=S[sel]); f=lambda x:pd.DataFrame(x[t0:t0+len(idx)][:,J],index=idx,columns=K); return f(r),f(a),f(e)
c=L.fillna(0).cumsum(); sc_=spy.cumsum(); alive=px.notna().rolling(3,min_periods=1).max().astype(bool)&px.notna()
def fwd(h): g=np.exp(c.shift(-h)-c)-1; g=g.clip(-1,5); s=np.exp(sc_.shift(-h)-sc_)-1; g=g.sub(s,axis=0).where(alive); g.iloc[-h:]=np.nan; return g[K]
def back(h): g=np.exp(c-c.shift(h))-1; s=np.exp(sc_-sc_.shift(h))-1; return g.where(px.shift(h).notna())[K],s
F={h:fwd(h) for h in(1,3,6)}; r1,s1=back(1); r3,s3=back(3); r6,s6=back(6); r12,s12=back(12); own=O['theme'][K]
def line(lab,m,ref=None,start='2020-01'):
    o=f'{lab:46s} n{int(m.loc[start:].sum().sum()):6d}'
    for h in(1,3,6):
        f=F[h].where(m).loc[start:]; mo=f.mean(axis=1)[f.notna().sum(axis=1)>=5]; 
        if ref is not None: mo=(mo-F[h].where(ref).loc[start:].mean(axis=1)).dropna()
        v=f.values[np.isfinite(f.values)]; o+=f' | {h}mo {mo.mean()*100:+5.1f} t{mo.mean()/mo.std()*np.sqrt(len(mo)/h):4.1f} mid{np.median(v)*100:+5.1f}'
        if h==3: yr=(mo.groupby(mo.index.year).mean()*100).round(0).fillna(0).astype(int).tolist()
    print(o,'| 3mo by yr',yr)
if __name__=='__main__':
    print('stocks matched',len(K),'of',px.shape[1]); hold=own>=1
    for sel in('all','big','stock sites'):
        R,A,E=nm(sel,1,12); rk=E.where(hold).rank(axis=1,pct=True); cov=(E>=1)&hold
        print('\n#####',sel,'| 1 month of headlines vs the 12 months before; difference from the same kind of stock without regard to news'); 
        WIN=(r6>.3)&(r6.sub(s6,axis=0)>0)&hold; BIGW=(r12>1)&hold
        for lab,base in(('any fund-owned',hold),('up 30%+ in 6mo',WIN),('doubled in 12mo',BIGW)):
            print(' --',lab); line('all of them vs SPY',base)
            line('  no headlines at all',base&(A==0)&(E<.5),base); line('  covered, normal',base&cov&(R<1.3)&(R>.7),base); line('  covered, gone quiet (<.5x)',base&cov&(R<.5),base)
            for a in(1.5,2,3): line(f'  pileup {a}x+',base&(R>=a)&(A>=3),base)
