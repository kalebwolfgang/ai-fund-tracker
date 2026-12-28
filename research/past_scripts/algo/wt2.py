exec(open('wt.py').read().split("# does it order")[0])
base3=pickle.load(open('wt.pkl','rb'))[0]; show('NOW: three teams',base3); keep={}
def go(n,Ls): p=account(Ls); keep[n]=p; e=np.diff(np.log(p))-np.diff(np.log(base3)); show(n,p); print('      against now: 20-23 %+.1f  24-26 %+.1f /yr'%tuple(x.mean()*25200 for x in(e[:T1[1]-A],e[T1[1]-A:])),flush=True); return p
q=lambda x:f(x+3e-4*ra(SIG),has&np.isfinite(x)); mv=W['month vs year']; robot=np.nan_to_num(W['month vs quarter'])>np.log(8)
S0=SIG+NEW/2
print('A. FOURTH TEAM'); 
for k in('week vs quarter','month vs year','month vs quarter','most read','busy days in 3 months'): go('+4th team: '+k,L+[q(ra(W[k]))])
go('+4th team: curious and strong',L+[q(ra(mv)+ra(SIG))]); go('+4th team: curious, price quiet',L+[q(ra(mv)-ra(SIG))]); go('+4th team: strong but nobody is looking',L+[q(ra(SIG)-ra(mv))]); go('+4th team: curious (robots out)',L+[f(ra(mv)+3e-4*ra(SIG),has&~robot)])
print('B. INSIDE THE TEAMS WE HAVE'); wd=lambda s:rk(np.where(wide,s,-9)); c=ra(np.where(has,mv,np.nan))
go('strength: + a little curiosity',[wd(S0+c/2),L[1],L[2]]); go('strength: - a little curiosity',[wd(S0-c/2),L[1],L[2]]); go('strength: only if curiosity is rising',[wd(np.where(c>=0,S0,-5)),L[1],L[2]]); go('strength: skip the most curious 10%',[wd(np.where(c<.4,S0,-5)),L[1],L[2]])
nm=np.where(np.isfinite(NEW),NEW,0); go('fame: + a little curiosity',[L[0],wd(ra(NEW)+c/2),L[2]]); go('fame: readers count as much as papers',[L[0],wd(ra(NEW)+ra(W['most read'])),L[2]]); go('managers: + a little curiosity',[L[0],L[1],wd((L[2]-.5)+c/2)])
go('all three: skip the most curious 10%',[wd(np.where(c<.4,x,-5)) for x in L])
pickle.dump(keep,open('wt2.pkl','wb'))
