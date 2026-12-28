from w2 import *
o=[];L_=[]
for s in(1,2): o+=pickle.load(open(f'w2_{s}.pkl','rb')); L_+=pickle.load(open(f'w4_{s}.pkl','rb'))
a=np.array([x[1] for x in o]); b=np.array(L_); print('early IR vs later IR across 10,000 recipes: correlation %.2f'%pd.Series(a[:,1]).corr(pd.Series(b[:,1]),method='spearman')); z=np.argsort(-a[:,1]); 
for k in(10,100,500,1000,10000): print('top',k,'early: extra early %.1f later %.1f, beat SPY later %.0f%%'%(a[z[:k],0].mean(),b[z[:k],0].mean(),(b[z[:k],0]>0).mean()*100))
def eff(m,Y): m=np.array(m); return (Y[m].mean()-Y[~m].mean()),(Y[m].mean()-Y[~m].mean())/np.sqrt(Y[m].var()/m.sum()+Y[~m].var()/(~m).sum())
R_=[]
for lab,m in [('check: '+names_[i],[i in c['checks'] for c,_ in o]) for i in gi]+[('market: '+names_[i],[c['mkt']==i for c,_ in o]) for i in mk]+[(f'{k}={v}',[c[k]==v for c,_ in o]) for k in('style','basew','buyq','sellq','cap','trail','maxhold','spots','fits','szp') for v in sorted({c[k] for c,_ in o},key=str)]:
    e,l=eff(m,a[:,1]),eff(m,b[:,1]); R_.append((lab,e[0],e[1],l[0],l[1],min(e[1],l[1]) if e[1]>0 and l[1]>0 else (max(e[1],l[1]) if e[1]<0 and l[1]<0 else 0)))
D_=pd.DataFrame(R_,columns='what early t_e later t_l both'.split()).round(2); print('HELPS IN BOTH'); print(D_[D_.both>1.5].sort_values('both',ascending=False).to_string(index=False)); print('HURTS IN BOTH'); print(D_[D_.both<-1.5].sort_values('both').to_string(index=False)); print('FLIPPED'); print(D_[(D_.t_e.abs()>4)&(D_.t_l.abs()>4)&(D_.t_e*D_.t_l<0)].to_string(index=False)); D_.to_pickle('w4a.pkl')
