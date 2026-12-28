from c7 import *
G_=pickle.load(open('G.pkl','rb')); _,GG,vv=G_; ix_=np.load('sml_base.npz')['ix']; jx={x:j for j,x in enumerate(ix_)}; q00=np.array(vv)-1; en=np.append(q00[1:],n)
def nb(x,excl=True):    # average of a stock's group, without itself
    o=np.full((n,m),np.nan)
    for v,_q,mem_ in GG:
        js=[jx[i] for i in mem_ if i in jx]; a,b=q00[v],en[v]
        if len(js)<3: continue
        y=np.where(U[a:b][:,js],x[a:b][:,js],np.nan); s=np.nansum(y,1)[:,None]; c=np.isfinite(y).sum(1)[:,None]; o[a:b,js]=(s-np.nan_to_num(y))/np.maximum(c-np.isfinite(y),1) if excl else s/np.maximum(c,1)
    return o
base3=pd.read_pickle('c7.pkl'); c_=np.cumsum(lr,0); above=c_>pd.DataFrame(c_).rolling(200,min_periods=150).mean().values
mS=np.nan_to_num(mgrS); nS_=Ra(news()); sS=Ra(SIG)
TRY={'area managers are buying into':q(Ra(nb(mS))),'area with buying, stock itself not yet':q(Ra(nb(mS))-Ra(mS)),'area in the news':q(Ra(nb(nS_))),'area in the news, stock not':q(Ra(nb(nS_))-Ra(nS_)),'strong area':q(Ra(nb(sS))),'strong area + new managers':q(Ra(nb(sS))+Ra(mS)),
'fame, only above 200 day':q(np.where(above,Ra(news()),-3)),'managers, only above 200 day':q(np.where(above,Ra(mgrS),-3)),'fame + strength':q(Ra(news())+Ra(SIG)),'managers + strength':q(Ra(mgrS)+Ra(SIG)),'fame, bad week':q(Ra(news())+.5*Ra(sx('last_week'))),'fame + managers':q(Ra(news())+Ra(mgrS)),
'snap back after a bad week':q(Ra(sx('snap_back_week'))),'overnight climbers':ST['overnight climbers'],'theme funds out of character':q(sum(Ra(sx('topic_'+k)) for k in('bigger_bet_than_usual','conviction_up','more_buyers_than_usual','newcomers'))),'stars vs crowd':q(Ra(sx('stars_vs_crowd'))),'calm winners':q(Ra(sx('calm'))+Ra(SIG)),'seasonal':q(Ra(sx('same_season')))}
if __name__=='__main__':
    b0=mix(base3); e0=show('THREE TEAMS',b0); print('   alone, then as a fourth team'); 
    for k,Q_ in TRY.items(): p=path(Q_,T); e=show(k,p); f=mix(base3+[p]); show('     + three teams',f); print('      alike with the three: %.2f'%np.corrcoef(e,e0)[0,1])
