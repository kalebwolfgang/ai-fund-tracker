from c2 import *
import itertools
F21=fwd(21); G21=np.full(L.shape,np.nan); G21[:-22]=np.exp(L[22:]-L[1:-21]); s21=np.full(n,np.nan); s21[:-22]=SP[22:]/SP[1:-21]
A,B_,Z=d2('2020-02-03'),d2('2023-12-29'),n-23
D=np.arange(A,Z,5); tr=D<B_-22; te=D>=B_
sig={k:np.asarray(X[i][D],np.float32) for i,k in enumerate(nm)}; sig['old_prices']=SIG[D]; sig['old_news']=NEW[D]
P=(U&many)[D]; Y=np.where(P,G21[D],np.nan); Ys=s21[D]
rr=lambda x:np.nan_to_num(pd.DataFrame(np.where(P,x,np.nan)).rank(axis=1,pct=True).values-.5).astype(np.float32)
sig={k:rr(v) for k,v in sig.items()}
def port(sc,N=30):
    v=np.where(P,sc,-9); idx=np.argpartition(-v,N,axis=1)[:,:N]; y=np.take_along_axis(np.nan_to_num(Y,nan=1.),idx,1).mean(1); 
    # turnover against the pick 21 days (about 4 weekly dates) before
    M=np.zeros(P.shape,bool); np.put_along_axis(M,idx,True,1); to=1-(M[4:]&M[:-4]).sum(1)/N; y=y.copy(); y[4:]-=2*.0015*to; return y
def score(y):
    e=np.log(y)-np.log(Ys); o=[]
    for m_ in(tr,te):
        z=e[m_]; o+=[z.mean()*12*100,z.mean()/z.std()*12**.5]
    # rolling half years, using every 4th week as a chain
    c=[]
    for s in range(4): q=e[s::4]; c+=list(pd.Series(q).rolling(6).sum().dropna()>0)
    return o+[np.mean(c)*100]
if __name__=='__main__':
    cand=['old_prices','old_news','night_gains_1yr','active_newcomers','strong_on_quiet_days','strong_on_good_days','strong_on_bad_days','last_month','last_week','topic_size_of_each_add','topic_points_added','higher_lows','hidden_gem','active_more_buyers_than_usual','active_bigger_bet_than_usual','active_conviction_up','leader_of_cousins','beta_free_12_1','stair_climber','day_minus_night','money_21d_vs_usual','big_money_days','strong_and_everybody_talks','snap_back_week']
    rows=[]
    for k in(1,2,3):
        for c in itertools.combinations(cand,k): rows.append([' + '.join(c)]+score(port(sum(sig[x] for x in c))))
    d=pd.DataFrame(rows,columns='combo tr trIR te teIR half'.split()); d.to_pickle('c3.pkl'); print(len(d),'combos; how well 2020-23 predicts 24-26: rank corr %.2f'%d.tr.corr(d.te,method='spearman'))
    print('all combos: avg train %+.1f test %+.1f; beat SPY in both %.0f%%'%(d.tr.mean(),d.te.mean(),((d.tr>0)&(d.te>0)).mean()*100)); print('singles'); print(d[:24].sort_values('tr',ascending=False).round(2).to_string())
    t=d.sort_values('trIR',ascending=False); print('BEST 15 on 2020-23 only'); print(t.head(15).round(2).to_string()); print('top 100 by train: avg test %+.1f, positive %.0f%%'%(t.te[:100].mean(),(t.te[:100]>0).mean()*100)); d['m']=np.minimum(d.trIR,d.teIR); print('BEST in both'); print(d.sort_values('m',ascending=False).head(20).round(2).to_string())
    f={}
    for r in d.sort_values('m',ascending=False).head(100).combo: 
        for x in r.split(' + '): f[x]=f.get(x,0)+1
    print(sorted(f.items(),key=lambda x:-x[1]))
