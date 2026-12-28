from opt1 import *
import multiprocessing as mp
q=v0=None
def bed(nm):
    out=[]
    for (r,m,E,K,X,g,b) in BD[nm]: out.append((r,m,E,K,X,b))
    return out
def job(a):
    nm,st,mku,ba,take=a; tot=[];R=[]; f=ST[st]
    for (r,m,E,K,X,b) in bed(nm):
        r=np.nan_to_num(r); IV=ivol(r,mku); P=np.cumprod(1+r,axis=0); e=E[2]&E[9]; k=X[2]==0
        ev=events(e,k,K[3],P,b,None,take,12,len(P))
        def path(g,x,y): p=f(P[x:y+1,g],IV[x:y+1,g],ba).copy(); p[-1]*=.997; return p
        p,rr=account(ev,b,len(P),m,path); tot.append(np.log(p[-1]/p[0])/len(p)*252); R+=[z[3] for z in rr]; 
    R=np.array(R); return a,(np.exp(np.mean(tot))-1)*100,R.mean()*100,np.median(R)*100,(R>0).mean()*100,len(R)

if __name__=='__main__':
    use=['stock','covered call, 30 delta','covered call, at the price','calls 80 delta, same exposure','calls at the price, same exposure','calls at the price, 2x exposure','far calls 25 delta, 10% of spot','all in, at the price']
    J=[(nm,s,m,.03,t) for nm in ('IND1 1930-76','IND2 1977-2025','SP groups 1987-2015','Your stocks, blind groups') for t in(.3,9) for m in(1.1,1.25) for s in use if s!='stock' or m==1.1]
    with mp.Pool(2) as p: Z=p.map(job,J,chunksize=1)
    D=pd.DataFrame([(a[0][:12],a[4],a[1],a[2],y) for a,y,*_ in Z],columns='bed take st iv y'.split()); print(D.pivot_table(index=['take','st','iv'],columns='bed',values='y',sort=False).round(1).to_string()); print({nm:round((np.exp(np.mean([np.log1p(m[b:]).mean()*252 for (r,m,E,K,X,b) in bed(nm)]))-1)*100,1) for nm in BD if nm!='Your 100 topics'}); pickle.dump(Z,open('/tmp/opt3.pkl','wb'))
