import io,contextlib
with contextlib.redirect_stdout(io.StringIO()):
    exec(open('s2.py').read().split('A=pd.Series(True')[0])
def go(minown,L,H_,side):
    cols=P.columns[(ow>=minown).values]; out=[]
    for i in range(L,len(days)-H_-1):
        s=peer(days[i-L],days[i]).reindex(cols).dropna(); k=max(5,int(len(s)*.2)); pick=(s.nsmallest(k) if side=='lag' else s.nlargest(k)).index
        a,b=days[i+1],days[i+1+H_]; r=(P.loc[b,pick]/P.loc[a,pick]-1).mean(); al=(P.loc[b,cols]/P.loc[a,cols]-1).mean()
        out.append((a,b,r*100,al*100,(C.SPY[b]/C.SPY[a]-1)*100,(C.QQQ[b]/C.QQQ[a]-1)*100,k))
    return pd.DataFrame(out,columns='buy sell picks same_group SPY QQQ n'.split())
for H_ in(3,5):
    for side in('lag','run'):
        d=go(5,5,H_,side); print('5+ managers',side,'hold',H_,d.iloc[:,2:].mean().round(2).to_dict(),'beat both',((d.picks>d.SPY)&(d.picks>d.QQQ)).sum(),'SPY',(d.picks>d.SPY).sum(),'QQQ',(d.picks>d.QQQ).sum(),'of',len(d))
        if side=='lag': print(d.round(1).to_string(index=False))
d=go(2,5,5,'lag'); print('2+ managers lag',d.iloc[:,2:].mean().round(2).to_dict(),((d.picks>d.SPY)&(d.picks>d.QQQ)).sum(),len(d))
d=go(0,5,5,'lag'); print('any stock lag',d.iloc[:,2:].mean().round(2).to_dict(),((d.picks>d.SPY)&(d.picks>d.QQQ)).sum(),len(d))
on=own['2026-12-23'].reindex(P.columns).fillna(0); s=peer(days[-6],days[-1]).reindex(on.index[on>=5]).dropna(); k=int(len(s)*.2); print('today list',len(s),k,[(nm[i],round(v*100,1)) for i,v in s.nsmallest(k).items()])
