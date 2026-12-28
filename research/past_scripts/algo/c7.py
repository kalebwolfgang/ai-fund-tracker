from c6 import *
V3=lambda Qs,T=T,**k:mix([path(x,T,**k) for x in Qs]); Qs=[O,Qn,Qm]
if __name__=='__main__':
    print('- luck check: three teams of RANDOM picks from the same widely owned stocks, same rules')
    rg=np.random.default_rng(5); L=[]
    for i in range(24):
        zq=[]
        for j in range(3):
            w=rg.normal(size=(n//63+2,m)); w=np.repeat(w,63,0)[:n]; zq.append(q(w))
        p=mix([path(x,T,vs=(0,9,18)) for x in zq]); e=np.diff(np.log(p))-np.diff(np.log(base)); y21=d2('2021-01-04')-A; L.append((ann(p,T),e.mean()/e.std()*252**.5,cons(p,A)[2],ann(p[y21:]/p[y21],(A+y21,Z))))
    L=np.array(L); print('random: avg %+.1f/yr, best %+.1f, ratio avg %.2f best %.2f, ahead over 6mo avg %.0f%% best %.0f%%; since 2021 avg %+.1f best %+.1f'%(L[:,0].mean(),L[:,0].max(),L[:,1].mean(),L[:,1].max(),L[:,2].mean(),L[:,2].max(),L[:,3].mean(),L[:,3].max()),flush=True)
    p=V3(Qs); y21=d2('2021-01-04')-A; show('three teams',p); print('three teams since 2021: %+.1f/yr; 24 votes since 2021: %+.1f; QQQ %+.1f'%(ann(p[y21:]/p[y21],(A+y21,Z)),ann(PT['strength + news (24 votes)'][y21:]/PT['strength + news (24 votes)'][y21],(A+y21,Z)),ann(np.cumprod(1+AS['QQQ'])[A+y21:]/np.cumprod(1+AS['QQQ'])[A+y21],(A+y21,Z))))
    l=np.diff(np.log(p)); qq=np.log1p(AS['QQQ'][A+1:Z+1]); s_=np.log1p(spr[A+1:Z+1]); av=np.array([np.log1p(np.nanmean(np.where((U&many)[t],r[t+1],np.nan))) for t in range(A,Z)])
    XX=np.column_stack([np.ones(Z-A),s_,qq-s_,av-s_]); c,*_=np.linalg.lstsq(XX,l,rcond=None); er=l-XX@c; se=np.sqrt(er.var()*np.linalg.inv(XX.T@XX)[0,0]); print('after taking out market, tech and average-stock moves: %+.1f/yr, t %.1f, market %.2f tech %.2f avg stock %.2f'%(c[0]*25200,c[0]/se,*c[1:]))
    print('- stress'); show('double cost',V3(Qs,cost=.003))
    for s0 in(7,14,28,42): pp=mix([path(x,T,s0=s0) for x in Qs]); print(f'start {s0} days later: {ann(pp,(A+s0,Z)):+.1f}/yr',end=' | ')
    print()
    for lag_ in(2,3,4,6):
        mg_=lambda x,sub=True:None
        Am_=Am['active']; h=np.maximum(Am_['holders'],1); b=Am_['n_new']+Am_['n_up']; us=lambda x:(np.nanmean(np.stack([b3(x,k) for k in(3,6,9,12)]),0),np.nanstd(np.stack([b3(x,k) for k in(3,6,9,12)]),0)); ph=Am_['pts']/h; u,v=us(ph); a1=(ph-u)/(v+.01); br=b/h; a2=br-us(br)[0]; nw=Am_['n_new']/(h+3); a3=nw-us(nw)[0]; cv=np.log(np.maximum(Am_['weight'],.01)/h); a4=cv-b3(cv,3); ii=np.clip(mo-lag_-months[0].ordinal,0,len(months)-1); show(f'manager data {lag_-1} months late',V3([O,Qn,q(sum(Ra(z_[ii]) for z_ in(a1,a2,a3,a4)))]))
    tp=q(sum(Ra(sx('topic_'+k)) for k in('bigger_bet_than_usual','conviction_up','more_buyers_than_usual','newcomers'))); show('managers team: theme funds only',path(tp,T)); 
    for k in('active_newcomers','active_bigger_bet_than_usual','active_conviction_up','active_more_buyers_than_usual'): show('three teams, managers by '+k[7:],V3([O,Qn,q(Ra(sx(k)))]))
    for i in range(4):
        kp=rg.random(m)<.7; f=lambda Q_:np.where(kp,Q_,-1); R2=[rk(np.where(kp&many,Q_,np.where(kp,-9,np.nan))) for Q_ in Qs]; show('random 70% of the stocks',V3(R2))
    print('- weights'); ps=[path(x,T) for x in Qs]
    for w in((.5,.25,.25),(.25,.5,.25),(.25,.25,.5),(.4,.2,.4)): show(f'weights strength/fame/managers {w}',mix(ps,w))
    pd.to_pickle(ps,'c7.pkl')
