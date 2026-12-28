import warnings; warnings.filterwarnings('ignore')
from day import *
st=list(range(START0,START0+190,10)); R,A,E=sig('n',7); loud=lambda i,j,G,P,a:'news' if G>=.3 and R[i,j]>=2 and (E[i,j]>=2 or A[i,j]>=6) else None
hw={j for j in range(100) if AREA[j] in('Chips','Optics and parts','Data centers')}; fl=names.index('Flash and hard drives')
def combo(rs,buy=None):
    o=[]
    for s in st:
        a=[sim(r,s,buy_ok=buy) for r in rs]; p=np.mean([x['path']/x['path'][0] for x in a],0); o.append((p[-1]-1,(p/np.maximum.accumulate(p)-1).min()))
    return np.array(o).mean(0)*100
for lab,rs in {'all cap30':[cap(.3)],'no cap':[None],'half cap30, half no cap':[cap(.3),None],'half cap30, half sell on headlines':[cap(.3),loud],'headlines only':[loud],'trail20':[trail(.2)],'trail25':[trail(.25)],'half cap30, half trail20':[cap(.3),trail(.2)]}.items():
    print(f'{lab:36s}',*[f'{t}: %.0f%% drop %.0f'%tuple(combo(rs,b_)) for t,b_ in(('all topics',None),('no flash',lambda i,j:j!=fl),('no AI hardware',lambda i,j:j not in hw))],sep=' | ')
i=ready; R30,A30,E30=sig('n',30); o=np.argsort(-R30[i]); print('LOUDEST NOW',[(names[j],int(A30[i,j]),round(E30[i,j]),round(R30[i,j],1),round(sc[i,j]*100)) for j in o[:10] if A30[i,j]>=10]); print('account buys',[(n,int(A30[i,names.index(n)]),round(R30[i,names.index(n)],1)) for n in('Finding weak spots','Cloud and remote access security','Firewalls','Device protection','IT services','Big drug makers','Lab tools','Gene reading machines','Stock exchanges and data','Card payments','Medical devices','Payment apps')])
# how loud was it at the top? biggest winners: day of the price peak vs day of most headlines
X_=np.cumprod(1+ret[:ready+1],0); 
for n in('Flash and hard drives','Memory chips','Optical transceivers','AI cloud renters','Quantum computers','Chip testing and packaging','Light-based chips','Bitcoin miners turned AI','Rockets','Rare earths','Uranium','On-site power'):
    j=names.index(n); w=range(START0-60,ready+1); pk=max(w,key=lambda t:X_[t,j]); nk=max(w,key=lambda t:R30[t,j] if A30[t,j]>=10 else 0); print(n,'price peak',days[pk],'loudest',days[nk],round(R30[nk,j],1),'x; at the price peak',round(R30[pk,j],1),'x; from loudest day to 3 months later %.0f%%'%((X_[min(nk+63,ready),j]/X_[nk,j]-1)*100))
