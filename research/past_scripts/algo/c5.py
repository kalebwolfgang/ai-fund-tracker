from c4 import *
sx=lambda k:np.asarray(X[nm.index(k)],np.float32)
Rk=lambda x:Ra(x); O=QQQ_['old'].copy(); big=many
q=lambda s:rk(np.where(many,s,-9)); strong=Ra(O)
ST={'strength + news (24 votes)':O,'news favorites':q(Ra(news())),'first-time buyers':q(Ra(newc())),'overnight climbers':q(Ra(sx('night_gains_1yr'))),'quiet climbers':q(Ra(sx('strong_on_quiet_days'))),'theme funds adding big':q(Ra(sx('topic_size_of_each_add'))),'managers bet bigger than usual':q(Ra(sx('active_bigger_bet_than_usual'))),'conviction rising':q(Ra(sx('active_conviction_up'))),
'strong stock, bad week':q(strong+Ra(sx('last_week'))),'more buyers than usual':q(Ra(sx('active_more_buyers_than_usual'))),'steady 12 month winners':q(Ra(sx('beta_free_12_1'))),'day buyers beat night':q(Ra(sx('day_minus_night'))),'good earnings twice':q(Ra(sx('two_good_earnings'))),'big money days':q(Ra(sx('big_money_days'))),'hidden gems':q(Ra(sx('hidden_gem')))}
# own the index, throw out losers
iw=Am['index']['weight'][np.clip(mo-1-months[0].ordinal,0,len(months)-1)]; iw=np.where(U&np.isfinite(iw),iw,0)
def index_like(tilt,a=A,b=Z,step=21,top=500,cost=.0015,off=0):
    w=np.zeros(m); out=np.ones(b-a+1); v=1.
    for t in range(a,b):
        g=(w*r[t+1]).sum(); v*=1+g; w=w*(1+r[t+1])/(1+g)
        if (t-a-off)%step==0 or t==a:
            z=iw[t].copy(); c=np.sort(z)[-top]; z[z<c]=0; z=z/z.sum(); z=z*tilt(t); z/=z.sum(); v*=1-cost*np.abs(z-w).sum(); w=z
        out[t+1-a]=v
    return out
T=(A,Z); base=SP[A:Z+1]/SP[A]
def show(n_,p):
    o=[]; 
    for a,b in((T1),(T2),(T3)): u=p[a-A:b-A+1]; u=u/u[0]; o.append(ann(u,(a,b)))
    e=np.diff(np.log(p))-np.diff(np.log(base)); print(f"{n_:44} 20-23 {o[0]:+5.1f} 24-25 {o[1]:+5.1f} 26 {o[2]:+5.1f} | all {ann(p,T):+5.1f}/yr ratio {e.mean()/e.std()*252**.5:5.2f} drop {st(p,A,Z)[3]:.0f} | ahead over 1/3/6/12mo",' '.join(f'{x:.0f}%' for x in cons(p,A)),flush=True); return e
if __name__=='__main__':
    E={};PT={}
    for k,Q in ST.items(): PT[k]=path(Q,T); E[k]=show(k,PT[k])
    print('- index without losers'); rankv=lambda s:pd.DataFrame(np.where(U,s,np.nan)).rank(axis=1,pct=True).values
    sc=rankv(np.where(True,SIG+NEW/2,0)); mg=rankv(newc())
    for k,f in {'index copy (check)':lambda t:1.,'drop worst 30% by strength+news':lambda t:np.nan_to_num(sc[t],nan=.5)>.3,'drop worst half':lambda t:np.nan_to_num(sc[t],nan=.5)>.5,'only best 30%':lambda t:np.nan_to_num(sc[t],nan=.5)>.7,'only best 15%':lambda t:np.nan_to_num(sc[t],nan=.5)>.85,'drop ones managers leave':lambda t:np.nan_to_num(mg[t],nan=.5)>.3,'best half on both':lambda t:(np.nan_to_num(sc[t],nan=.5)>.5)&(np.nan_to_num(mg[t],nan=.5)>.5)}.items(): PT[k]=index_like(f); E[k]=show(k,PT[k])
    pickle.dump((E,PT),open('c5.pkl','wb')); K=list(E); print('how alike their wins are (1 = same):'); print(pd.DataFrame(E).corr().round(1).to_string())
