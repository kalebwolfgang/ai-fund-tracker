exec(open('a2.py').read().split("if __name__")[0])
X,m,c,nt,x,R,P,z=pickle.load(open('A.pkl','rb')); yrs=[1929]+list(range(1935,2026,5))+[2027]; EB=[(a*10000+101,b*10000) for a,b in zip(yrs[:-1],yrs[1:])]
B=Bed(X,m,c,x,R,z,EB); nb=len(EB)
q=np.array([(B.era==i).sum() for i in range(nb)])
def wf(K,mode,cap=None):
    P_=np.zeros(B.W); picks=[]
    for b in range(6,nb):
        past=slice(0,b); t=(T[:,past]*np.sqrt(q[past])).sum(1)/np.sqrt(q[past].sum()); 
        if mode=='steady': w=np.sort(T[:,past],axis=1)[:,:max(1,b//3)].mean(1)   # judged on its worst third of past periods
        else: w=t
        w=np.where((H[:,past]>.5).mean(1)>.8,w,-9); 
        if cap: w=np.where(ru[:,4]==cap,w,-9)
        top=np.argsort(-w)[:K]; _,p=B.run(ru[top],path=True); P_[B.era==b]=p[:,B.era==b].mean(0); picks.append(top)
    return P_,picks
f=lambda v:np.mean(v)*5200
dec=[(1960,1970),(1970,1980),(1980,1990),(1990,2000),(2000,2010),(2010,2020),(2020,2026)]
# the two families, all neighbours averaged, by decade
I={n:i for i,n in enumerate(B.names)}; XI={n:i for i,n in enumerate(B.xn)}
def fam(name,need,anyof,exits,cap=5):
    r=[(tuple(sorted(set(need+[a])))+(-1,-1,-1))[:3]+(XI[e],cap) for a in anyof for e in exits]; _,p=B.run(r,path=True); P_=p.mean(0); live=B.d>19300101; e=P_[live]; mk=B.mk[live]; b=np.cov(e,mk)[0,1]/mk.var(); a=e-b*mk
    each=p[:,live].mean(1)*5200; print(f'{name:55s} {len(r)} versions: extra {f(e):.1f}/yr t {e.mean()/e.std()*len(e)**.5:.1f} riskadj t {a.mean()/a.std()*len(e)**.5:.1f}, worst version {each.min():.1f} | by decade',[float(round(f(P_[(B.d>=a_*10000)&(B.d<b_*10000)]),1)) for a_,b_ in [(1930,1940),(1940,1950),(1950,1960)]+dec]); return P_
lead=[I[k] for k in('ahead: line>100d','ahead: line>200d','ahead 5+ in 3mo','ahead 10+ in 3mo','ahead 10+ in 6mo','ahead 6mo, 1 swing','ahead 6mo, 1.5 swings','ahead 12mo, 1 swing','top 10 in 6mo','top 10 in 12mo')]; ex=['stop 15% off lead','slow MACD<0','risk-adjusted lead gone (12mo)','12mo lead gone','line<200d']
for cap in(3,5): 
    print('max held',cap)
    fam('any leader',[],lead,ex,cap); fam('SLUMP LEADER: steady + market in slump',[I['steady: wins 54%+ of days'],I['market <200d']],lead,ex,cap); fam('leader + market in slump',[I['market <200d']],lead,ex,cap); fam('leader + market NOT in slump',[I['market >200d']],lead,ex,cap); fam('steady leader + market NOT in slump',[I['steady: wins 54%+ of days'],I['market >200d']],lead,ex,cap); fam('steady leader',[I['steady: wins 54%+ of days']],lead,ex,cap)
    fam('QUIET COMEBACK: lagged 3yrs, no jolt',[I['comeback: lagged for 3yrs before'],I['no jolt']],lead,ex,cap); fam('comeback only',[I['comeback: lagged for 3yrs before']],lead,ex,cap); fam('comeback WITH jolt',[I['comeback: lagged for 3yrs before'],I['jolt: a 3.5x up day in 3mo']],lead,ex,cap); fam('already led 3yrs',[I['already led for 3yrs']],lead,ex,cap); fam('LONER leader, no jolt',[I['loner: low tie to market'],I['no jolt']],lead,ex,cap); fam('comeback + loner',[I['comeback: lagged for 3yrs before'],I['loner: low tie to market']],lead,ex,cap); fam('comeback + slump',[I['comeback: lagged for 3yrs before'],I['market <200d']],lead,ex,cap)
