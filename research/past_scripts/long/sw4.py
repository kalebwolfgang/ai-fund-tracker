import os,sys; os.chdir('/home/claude/long'); sys.path[:0]=['/home/claude/long','/home/claude/ai-fund-tracker']
import pickle,numpy as np,pandas as pd
from sw2 import EN,KN,XN,SL,TR,MH,TP,ID,GT,KE
A=[pickle.load(open(f'/tmp/swr{s}.pkl','rb')) for s in(1,2)]; seen=set(); rules=[];R={k:[] for k in A[0][1]}
for ru,re in A:
    for i,q in enumerate(ru):
        if q in seen: continue
        seen.add(q); rules.append(q)
        for k in R: R[k].append(re[k][i])
R={k:np.array(v) for k,v in R.items()}; Q=np.array(rules); beds=list(R); print(len(Q),'rules'); SHv={'IND1 1930-76':'I1','IND2 1977-2025':'I2','SP groups 1987-2015':'SP','Nasdaq groups 2019-23':'NQ','Your stocks, blind groups':'BL','Your 100 topics':'T100'}
XM=pd.DataFrame({SHv[k]:R[k][:,0]-R[k][:,2] for k in beds}); XG=pd.DataFrame({SHv[k]:R[k][:,0]-R[k][:,1] for k in beds}); DD=pd.DataFrame({SHv[k]:R[k][:,3] for k in beds}); SR=pd.DataFrame({SHv[k]:R[k][:,4] for k in beds}); RK=XM.rank(pct=True)
nm=[EN,KN,XN,SL,TR,[abs(x) for x in MH],TP,['cash','SPY'],['always','only when SPY above 100-day'],KE]; names=['ENTRY','RANK','EXIT','SLOTS','TRAIL STOP','SELL AFTER DAYS','TAKE PROFIT','IDLE','GATE','DROP OUT OF TOP x SLOTS']
for c in range(10):
    g=XM.groupby(Q[:,c]).median(); g['sh']=SR.groupby(Q[:,c]).median().mean(axis=1); g['dd']=DD.groupby(Q[:,c]).median().mean(axis=1); g['rk']=RK.groupby(Q[:,c]).mean().mean(axis=1); g.index=[nm[c][ID[i] if names[c]=='IDLE' else i] for i in g.index]; print('\n',names[c]); print(g.sort_values('rk',ascending=False).round(2).to_string())
old=RK[['I1','I2','SP','NQ']].mean(axis=1); 
def show(q): return f"{EN[q[0]]} | rank {KN[q[1]]} | sell {XN[q[2]]} | {SL[q[3]]} slots | trail {TR[q[4]]} | days {abs(MH[q[5]])} | tp {TP[q[6]]} | idle {'SPY' if ID[q[7]] else 'cash'} | gate {q[8]} | keep {KE[q[9]]}"
print('\nlink between old markets and yours: rank corr',RK.corr().round(2).to_string())
top=old.sort_values(ascending=False).index[:180]; print('best 1%% on old markets, how they do on yours: BL extra vs SPY %.1f (all rules %.1f) T100 %.1f (all %.1f), share beating SPY %.0f%% / %.0f%%'%(XM.BL[top].median(),XM.BL.median(),XM.T100[top].median(),XM.T100.median(),(XM.BL[top]>0).mean()*100,(XM.T100[top]>0).mean()*100))
t2=XM.T100.sort_values(ascending=False).index[:180]; print('best 1%% on YOUR topics, on the others: '+str(XM.loc[t2].median().round(1).to_dict())+' all rules '+str(XM.median().round(1).to_dict())); 
print('\nTOP by old markets'); 
for i in top[:15]: print(XM.loc[i].round(1).to_dict(),'dd',DD.loc[i].round(0).to_dict(),show(Q[i]))
print('\nTOP by all six'); al=RK.mean(axis=1)
for i in al.sort_values(ascending=False).index[:15]: print(XM.loc[i].round(1).to_dict(),'dd',DD.loc[i].round(0).to_dict(),show(Q[i]))
print('\nTOP by T100 only')
for i in t2[:8]: print(XM.loc[i].round(1).to_dict(),'dd',DD.loc[i].round(0).to_dict(),show(Q[i]))
print('\nswing only (sell within 63 days or fast exits): top all six'); av=R['Your 100 topics'][:,9]/np.maximum(R['Your 100 topics'][:,5],1); av2=R['IND2 1977-2025'][:,9]/np.maximum(R['IND2 1977-2025'][:,5],1)
for i in al[(av2<45)].sort_values(ascending=False).index[:10]: print(round(av[i]),round(av2[i]),XM.loc[i].round(1).to_dict(),'dd',DD.loc[i].round(0).to_dict(),show(Q[i]))
h=pd.cut(av2,[0,5,10,20,40,80,160,9999]); print('\nby average days held (industries)'); print(XM.groupby(h).median().round(1).to_string())
