from z3h import *
import sim8 as s
R=np.nan_to_num(s.R); ix=s.sy.index; qs=R[:,ix('QQQ')]-R[:,ix('SPY')]; spy=R[:,ix('SPY')]
# how tech-like is each group, using only the year before it was formed
NGr=len(s.G); beta=np.full(NGr,np.nan)
for g in range(NGr):
    q=nw['q0'][nw['gvi'][g]]; a=max(1,q-252); m=nw['MEM'][g]; m=m[m>=0]; r=np.clip(R[a:q+1][:,m],-.5,1).mean(1)
    X=np.column_stack([np.ones(len(r)),spy[a:q+1],qs[a:q+1]]); beta[g]=np.linalg.lstsq(X,r,rcond=None)[0][2]
rk=np.zeros(NGr)
for a,b in zip(nw['first'],nw['first'][1:]): rk[a:b]=pd.Series(beta[a:b]).rank(pct=True).values
size=[len([x for x in m if x>=0]) for m in nw['MEM']]
print('groups',NGr,'share with positive tech tilt',(beta>0).mean().round(2),'stocks per quarter',[len(np.unique(nw['MEM'][a:b][nw['MEM'][a:b]>=0])) for a,b in list(zip(nw['first'],nw['first'][1:]))[::5]])
# sample names of most / least techy in last quarter
a,b=nw['first'][-2],nw['first'][-1]; o=np.argsort(beta[a:b])+a
for lab,l in(('least',o[:4]),('middle',o[len(o)//2-1:len(o)//2+2]),('most',o[-4:])): 
    for g in l: print(lab,round(beta[g],2),[s.sy[x] for x in nw['MEM'][g] if x>=0][:9])
B=P['N']['base']; f0=(np.nan_to_num(nw['F']['fits'])>0)&(B>=.6); X0=~(B>=.4); N=E[6:]
def t(k,m):
    ok=f0&m[:,None]; r=[rn(nw,B,ok,X0,a,b,starts=range(0,40,4)) for q,d,a,b in N]; print(f'{k:36s} extra/yr vs SPY',[round(float(x[0]),1) for x in r],'drop',[round(float(x[2])) for x in r],'trades',[round(float(x[3])) for x in r])
t('all groups',rk>=0); t('most tech-like half',rk>.5); t('least tech-like half',rk<=.5); t('most tech-like third',rk>.667); t('middle third',(rk>.333)&(rk<=.667)); t('least tech-like third',rk<=.333); t('leans tech (tilt>0)',beta>0); t('leans away (tilt<=0)',beta<=0)
rng=np.random.default_rng(0); z=[[rn(nw,B,f0&(rng.random(NGr)>.5)[:,None],X0,a,b,starts=(0,10,20))[0] for q,d,a,b in N] for _ in range(30)]; print('random half',np.mean(z,0).round(1),'sd',np.std(z,0).round(1))
# plain average return of the pools, equal weight, by year
cal=np.array(nw['cal']); 
def pool(m):
    out=np.zeros(len(cal)); 
    for v in range(len(nw['q0'])):
        a=nw['q0'][v]; e=nw['q0'][v+1] if v+1<len(nw['q0']) else len(cal)-1; g=[i for i in range(nw['first'][v],nw['first'][v+1]) if m[i]]; mm=[nw['MEM'][i][nw['MEM'][i]>=0] for i in g]; L=nw['LV']
        p=np.mean([ (L[a:e+1][:,x]/L[a,x]).mean(1) for x in mm],0); out[a+1:e+1]=np.diff(p)/p[:-1]
    return out
for k,m in(('own ALL groups',rk>=0),('own tech half',rk>.5),('own other half',rk<=.5)):
    r=pool(m); print(k,{y:round((np.prod(1+r[cal//10000==y])-1)*100) for y in range(2020,2027)})
print('QQQ',{y:round((np.prod(1+R[cal//10000==y,ix('QQQ')])-1)*100) for y in range(2020,2027)}); print('SPY',{y:round((np.prod(1+spy[cal//10000==y])-1)*100) for y in range(2020,2027)}); print('RSP',{y:round((np.prod(1+R[cal//10000==y,ix('RSP')])-1)*100) for y in range(2020,2027)})
