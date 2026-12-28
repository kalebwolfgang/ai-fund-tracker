from opt2 import *
fl=names.index('Flash and hard drives')
def run(nm,take,drop,mku=1.1):
    IV=ivol(RR,mku); f=ST[nm]; memo={}; E2=E.copy(); 
    if drop: E2[:,fl]=False
    def path(g,x,y):
        if (g,x,y) not in memo: p=np.mean([f(PX[x:y+1,j],IV[x:y+1,j],.03) for j in us[g] if np.isfinite(PX[x,j])],axis=0); p[-1]*=.997; memo[g,x,y]=p
        return memo[g,x,y]
    return np.mean([account(events(E2,K,XX,Pt,s,ar,take),s,len(S),mk,path)[0][-1]*100-100 for s in range(b0,b0+40,4)])
for t in(.3,9):
    for d in(0,1): print('take',t,'without flash' if d else 'all',{n:round(run(n,t,d)) for n in('stock','covered call, 30 delta','calls 80 delta, same exposure','calls at the price, same exposure','calls at the price, 2x exposure','far calls 25 delta, 10% of spot','all in, at the price')},flush=True)
Z=pickle.load(open('/tmp/opt2.pkl','rb')); D={(z[0][0],z[0][3]):z[4].r.values for z in Z[:18]}
for t in(.3,9): a,b=D['stock',t],D['calls at the price, same exposure',t]; print(t,'n',len(a),'call beat stock %.0f%%'%((b>a).mean()*100),'stock>30%% %.0f%%'%((a>.3).mean()*100),'top5 share %.0f%%'%(np.sort(a)[::-1][:len(a)//20].sum()/a.sum()*100))
