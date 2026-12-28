from z3h import *
import sim8 as s
F=ch(); g=lambda k:np.array(s.F[s.fi[k]],np.float32)
def rank(x):
    o=np.full(x.shape,.5,np.float32)
    for a,b in zip(nw['first'],nw['first'][1:]): o[a:b]=pd.DataFrame(x[a:b]).rank(pct=True).fillna(.5).values
    return o
hr30,hr7,dr30,dr7,net,hgr=[np.nan_to_num(g(k)) for k in('hr30','hr7','dr30','dr7','net','hgr')]; rd,rn_,rh=rank(g('dr30')),rank(g('net')),rank(g('hr30'))
B=P['N']['base']; fo=(np.nan_to_num(nw['F']['fits'])>0)&(B>=.6); S0=F['order'](P['N']); A0=F['allow'](P['N']); X0=~(B>=.4)
def t(k,S=S0,al=None,X=X0):
    ok=fo&A0 if al is None else fo&A0&al
    r=[rn(nw,S.astype(np.float32),ok,X,a,b,starts=range(0,40,4)) for q,d,a,b in E[6:]]; print(f'{k:44s}',[round(x[0],1) for x in r],'IR',[round(x[1],2) for x in r],'trades',[round(x[3]) for x in r])
t('challenger, no news'); 
for k,m in {'skip headline burst':hr7<2,'skip name drop burst':dr7<1.4,'only quiet headlines':rh<.5,'only quiet name drops':rd<.5,'only loud name drops':rd>.5,'only loud headlines':rh>.5,'only funds buying':rn_>.5,'only funds selling':rn_<.5,'new owners 5%+':hgr>.05}.items(): t(k,al=m)
for k,m in {'first if quiet name drops':rd<.3,'first if loud name drops':rd>.7,'first if funds buying most':rn_>.7,'first if funds selling most':rn_<.3}.items(): t(k,S=S0+.2*m)
for k,m in {'sell on headline burst 2x':hr7>2,'sell on headline burst 3x':hr7>3,'sell on name drop burst 1.4x':dr7>1.4,'sell on name drop burst 2x':dr7>2}.items(): t(k,X=X0|m)
