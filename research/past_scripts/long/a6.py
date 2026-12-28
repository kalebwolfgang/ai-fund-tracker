exec(open('a2.py').read().split("if __name__")[0])
X,m,c,nt,x,R,P,z=pickle.load(open('A.pkl','rb')); f=lambda v:float(np.mean(v)*5200)
LEAD=['ahead: line>100d','ahead: line>200d','ahead 5+ in 3mo','ahead 10+ in 3mo','ahead 10+ in 6mo','ahead 6mo, 1 swing','ahead 6mo, 1.5 swings','ahead 12mo, 1 swing','top 10 in 6mo','top 10 in 12mo']; EX=['stop 15% off lead','slow MACD<0','risk-adjusted lead gone (12mo)','12mo lead gone','line<200d']
FAM={'any leader':[],'slump leader':['steady: wins 54%+ of days','market <200d'],'quiet comeback':['comeback: lagged for 3yrs before','no jolt'],'quiet loner':['loner: low tie to market','no jolt'],'quiet leader':['no jolt'],'quiet+slump':['no jolt','market <200d'],'loner+slump':['loner: low tie to market','market <200d'],'comeback+slump':['comeback: lagged for 3yrs before','market <200d']}
def famrules(B,need,cap):
    I={n:i for i,n in enumerate(B.names)}; XI={n:i for i,n in enumerate(B.xn)}; return [(tuple(sorted({I[k] for k in need}|{I[a]}))+(-1,-1,-1))[:3]+(XI[e],cap) for a in LEAD for e in EX]
def st(e,mk,lab,dec,d):
    b=np.cov(e,mk)[0,1]/mk.var(); a=e-b*mk; v=np.cumprod(1+mk+e); vm=np.cumprod(1+mk); y=pd.Series(e+mk).groupby(d//10000).apply(lambda s:(1+s).prod())-pd.Series(mk).groupby(d//10000).apply(lambda s:(1+s).prod())
    print(f'{lab:48s} extra {f(e):4.1f}/yr t {e.mean()/(e.std()+1e-9)*len(e)**.5:4.1f} riskadj t {a.mean()/(a.std()+1e-9)*len(e)**.5:4.1f} years ahead {(y>0).mean()*100:.0f}% worst drop {((v/np.maximum.accumulate(v)).min()-1)*100:.0f} ({((vm/np.maximum.accumulate(vm)).min()-1)*100:.0f}) |',[round(f(e[(d>=p*10000)&(d<q*10000)]),1) for p,q in dec])
DEC=[(1930,1940),(1940,1950),(1950,1960),(1960,1970),(1970,1980),(1980,1990),(1990,2000),(2000,2010),(2010,2020),(2020,2026)]
if __name__=='__main__':
    B=Bed(X,m,c,x,R,z,[(19300101,20991231)]); live=B.d>=19300101; d=B.d[live]; mk=B.mk[live]; PP={}
    for cap in(3,5):
        for k,n in FAM.items(): _,p=B.run(famrules(B,n,cap),path=True); PP[k,cap]=p.mean(0)[live]
    pool={cap:np.mean([PP[k,cap] for k in('slump leader','quiet comeback','quiet loner')],axis=0) for cap in(3,5)}
    st(pool[3],mk,'POOL of 3 families, max 3',DEC,d); st(pool[5],mk,'POOL, max 5',DEC,d); st(PP['any leader',5],mk,'any leader, max 5',DEC,d)
    ewx=pd.Series(X.mean(axis=1).values-m.values,X.index); wide=pd.Series(np.nan_to_num(ewx.values).cumsum(),X.index)
    for lab,e in (('POOL3',pool[3]),('any leader',PP['any leader',5]),('slump',PP['slump leader',3]),('comeback',PP['quiet comeback',3]),('loner',PP['quiet loner',3])):
        print('--',lab); s=pd.Series(e); cum=s.cumsum()
        for L in(26,52,104,156): g=(cum>cum.rolling(L).mean()).shift(1).fillna(False).values; st(np.where(g,e,0),mk,f'  only when it has been working ({L} wk avg) on {g.mean()*100:.0f}%',DEC,d)
        for L in(126,252,504): g=(wide>wide.shift(L)).reindex(B.d).values[live]; st(np.where(g,e,0),mk,f'  only when avg industry beat market {L}d on {g.mean()*100:.0f}%',DEC,d)
        g=(wide>wide.shift(252)).reindex(B.d).values[live]&(cum>cum.rolling(52).mean()).shift(1).fillna(False).values; st(np.where(g,e,0),mk,f'  both on {g.mean()*100:.0f}%',DEC,d)
