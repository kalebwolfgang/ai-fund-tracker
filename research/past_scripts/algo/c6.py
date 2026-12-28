from c5 import *
E,PT=pickle.load(open('c5.pkl','rb'))
def mix(ps,ws=None,every=63):
    ws=np.ones(len(ps))/len(ps) if ws is None else np.array(ws,float); R_=np.array([p[1:]/p[:-1]-1 for p in ps]); w=ws.copy(); v=1.; o=[1.]
    for t in range(R_.shape[1]):
        g=(w*R_[:,t]).sum(); v*=1+g; w=w*(1+R_[:,t])/(1+g); o.append(v)
        if (t+1)%every==0: v*=1-.0015*np.abs(w-ws).sum(); w=ws.copy()
    return np.array(o)
mgrS=Ra(newc())+Ra(sx('active_bigger_bet_than_usual'))+Ra(sx('active_conviction_up'))+Ra(sx('active_more_buyers_than_usual'))
purestrength=q(Ra(SIG)); teamS=q(Ra(SIG)+Ra(sx('night_gains_1yr'))+Ra(sx('strong_on_quiet_days')))
Qm=q(mgrS); Qn=ST['news favorites']
def years(p):
    y=np.array([c[:4] for c in cal[A:Z+1]]); o=[]
    for a in sorted(set(y)): i=np.where(y==a)[0]; j=max(i[0]-1,0); o.append(f"{a} {(p[i[-1]]/p[j]-base[i[-1]]/base[j])*100:+.0f}")
    return ' '.join(o)
if __name__=='__main__':
    V_={}
    for sc_ in(.10,.15,.25,None):
        a,s_,b,c=[path(Q_,T,scale=sc_ or 9.) for Q_ in(O,purestrength,Qn,Qm)]; V_[sc_]=(a,b,c); print('share in picks grows with swing limit',sc_); show('  24 votes',a); show('  strength only',s_); show('  fame',b); show('  managers out of character (all 4)',c); p=mix([a,b,c]); e=show('  THREE TEAMS, equal',p); print('     by year, points ahead of SPY:',years(p)); p=mix([s_,b,c]); show('  three pure teams (no news in strength)',p); show('  votes + managers',mix([a,c])); show('  votes + fame',mix([a,b]))
    print('24 votes by year:',years(V_[.10][0])); pickle.dump(V_,open('c6.pkl','wb'))
    print('- one list instead: add the three scores together'); show('one combined score',path(q(Ra(SIG)+Ra(news())+Ra(mgrS)),T)); 
    print('- only stocks two teams agree on'); g=(Ra(SIG)>.2).astype(float)+(Ra(news())>.2)+(Ra(mgrS)>.2); show('2+ teams agree, ranked by total',path(q(np.where(g>=2,Ra(SIG)+Ra(news())+Ra(mgrS),-3)),T)); show('all 3 agree',path(q(np.where(g>=3,Ra(SIG)+Ra(news())+Ra(mgrS),-3)),T))
    print('- lean toward the team that has been winning'); R3=np.array(V_[.15])
    for look in(63,126,252):
        w=np.ones(3)/3; v=1.; o=[1.]; R_=R3[:,1:]/R3[:,:-1]-1
        for t in range(R_.shape[1]):
            g_=(w*R_[:,t]).sum(); v*=1+g_; w=w*(1+R_[:,t])/(1+g_); o.append(v)
            if (t+1)%21==0 and t>look: k=np.argsort(-(R3[:,t+1]/R3[:,t+1-look])); nw=np.zeros(3); nw[k[0]]=.6; nw[k[1]]=.4; v*=1-.0015*np.abs(w-nw).sum(); w=nw
        show(f'lean to the hot team, {look} days',np.array(o))
