from k2 import *
fn=f_('fnet'); fa=f_('fact'); ow=f_('fown'); hr=f_('headr21'); mx=f_('maxday'); h252=f_('hi252'); ADV=f_('adv')
B=SIG+NEW/2; no=lambda S,bad:np.where(bad,-9,S)
R_=[]
def go(name,S,**o):
    c=[name]
    for T in(T1,T2): p,to=multi(S,*T,**dict(dict(N=30),**o)); s=st(p,*T); c+=[s[0]-s[1],s[2],s[3]]
    # each calendar year
    p,_=multi(S,T1[0],T2[1],**dict(dict(N=30),**o)); L=[]; ys=['2020','2021','2022','2023','2024','2025']; ix_=[i for i in range(T1[0],T2[1]+1)]; yy=np.array([cal[i][:4] for i in ix_]); m=SP[T1[0]:T2[1]+1]
    for y in ys: j=np.where(yy==y)[0]; a=max(j[0]-1,0); L.append((p[j[-1]]/p[a]-m[j[-1]]/m[a])*100)
    R_.append(c+[to]+L); print(f"{name:44} 20-23 {c[1]:+5.1f} ({c[2]:+.2f}) dd {c[3]:.0f} | 24-25 {c[4]:+5.1f} ({c[5]:+.2f}) dd {c[6]:.0f} | turn {to:.1f} | "+' '.join(f'{y[2:]}:{v:+.0f}' for y,v in zip(ys,L)),flush=True)
if __name__=='__main__':
    print('extra a year over SPY, (steadiness), worst drop'); go('signals',SIG); go('signals + news',B); go('signals + size instead of news',SIG+ADV/2); go('signals + a little news',SIG+NEW/4); go('signals + much news',SIG+NEW)
    print('- funds as a veto'); 
    for q in(.4,.3,.2,0): go(f'skip the {50-q*100:.0f}% funds bought most',no(B,fn>q))
    go('skip the 20% funds SOLD most (opposite test)',no(B,fn<-.3)); go('only owned by many managers (top half)',no(B,fa<0)); go('only owned by few managers',no(B,fa>0)); go('many managers + skip crowded 20%',no(B,(fa<0)|(fn>.3)))
    print('- news as a veto'); go('skip headline bursts (top 20%)',no(B,hr>.3)); go('only with a headline burst',no(B,hr<.2)); 
    print('- price extras'); go('skip lottery stocks (biggest day jumps, top 20%)',no(B,mx>.3)); go('only near 1 year high (top half)',no(B,h252<0))
    print('- how many, how often'); 
    for N in(10,15,20,50): go(f'{N} stocks',B,N=N)
    for s in(10,42,63): go(f'check every {s} days',B,step=s)
    go('keep longer (top 40%)',B,keep=.6); go('keep shorter (top 10%)',B,keep=.9)
    pickle.dump(R_,open('k3.pkl','wb'))
