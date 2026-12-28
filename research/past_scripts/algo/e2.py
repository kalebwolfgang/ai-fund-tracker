from e1 import *
def total_limit(ps,lim,every=21,maxlev=1.):  # ps run without own limits; the whole mix is dialed against SPY so it swings at most lim
    R_=np.array([p[1:]/p[:-1]-1 for p in ps]).mean(0); s=spr[A+1:Z+1]; w=1.; v=1.; o=[1.]; pic=1.; idle=0.
    for t in range(len(R_)):
        v_=pic*(1+R_[t])+idle*(1+s[t]); o.append(o[-1]*v_); pic,idle=pic*(1+R_[t])/v_,idle*(1+s[t])/v_
        if (t+1)%every==0 and t>62: x=R_[t-62:t+1]-s[t-62:t+1]; e=min(maxlev,lim/(x.std()*252**.5+1e-9)); c=2*abs(e-pic)*.0015; o[-1]*=1-c; pic,idle=e,1-e
    return np.array(o)
if __name__=='__main__':
    fA=TRY['fame, only above 200 day']; mA=TRY['managers, only above 200 day']; sA=q(np.where(above,Ra(SIG)+Ra(news())/2,-3))
    Pn={k:[path(x,T,scale=s_) for x in(O,Qn,Qm,fA,mA)] for k,s_ in(('.10',.10),('none',9.))}
    show('LEADER (each team limited to 10)',mix(Pn['.10'][:3])); show('fame only above 200 day',mix([Pn['.10'][i] for i in(0,3,2)])); show('fame + managers only above 200 day',mix([Pn['.10'][i] for i in(0,3,4)]))
    print('- let teams run, limit the whole account instead')
    for l in(.06,.08,.10,.12): p=total_limit(Pn['none'][:3],l); show(f'whole account swing {l:.0%}',p); print('    ',years(p))
    for l in(.08,.10): p=total_limit([Pn['none'][i] for i in(0,3,2)],l); show(f'  with fame above 200 day, {l:.0%}',p); print('    ',years(p))
    print('- team money by how calm each team has been'); R3=np.array(Pn['none'][:3]); B_s=base
    for look in(126,252):
        w=np.ones(3)/3; o=[1.]; X_=R3[:,1:]/R3[:,:-1]-1; s=spr[A+1:Z+1]
        for t in range(X_.shape[1]):
            g_=(w*X_[:,t]).sum(); o.append(o[-1]*(1+g_)); w=w*(1+X_[:,t])/(1+g_)
            if (t+1)%63==0 and t>look: iv=1/(X_[:,t-look+1:t+1]-s[t-look+1:t+1]).std(1); nw=iv/iv.sum(); o[-1]*=1-.0015*np.abs(w-nw).sum(); w=nw
        show(f'calmer teams get more ({look} days)',np.array(o))
    print('- fewer or more stocks per version')
    for nm_,vs in(('10 stocks',[i for i in range(24) if V[i]['N']==10]),('20',[i for i in range(24) if V[i]['N']==20]),('30',[i for i in range(24) if V[i]['N']==30]),('check monthly',range(0,12,2)),('check every 2 months',range(12,24,2)),('keep till out of top 30%',[i for i in range(24) if V[i]['keep']==.7]),('keep till out of top 15%',[i for i in range(24) if V[i]['keep']==.85])): show(nm_,mix([path(x,T,vs=vs) for x in(O,Qn,Qm)]))
