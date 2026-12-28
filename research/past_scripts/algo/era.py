import fine; from fine import *
PZ=pickle.load(open('PZ.pkl','rb')); rng=np.random.default_rng(0)
D=[(d2('2020-01-02'),d2('2022-12-30')),(d2('2022-12-30'),n-1),(d2('2025-07-01'),n-1)]
for k in(550,800,1000):
    d=mk([(q,cut(ix,Z,k)) for q,ix,Z in PZ]); print(k,' | '.join('%.1f vs %.1f dd %.0f'%tuple(play(d,a,b)[:3]) for a,b in D)); del d
F3=mk([(q,cut(ix,Z,300)) for q,ix,Z in PZ]); F6=mk([(q,cut(ix,Z,650)) for q,ix,Z in PZ])
def tot(g,a,b): return (LV[b,g]/LV[a,g]).mean()-1
print('18 month eras: total gain | SPY | honest 300 | honest 650 | hindsight list of 100 (56% winners) | same size list, no lean')
for y in('2020-01-02','2020-07-01','2021-01-04','2021-07-01','2022-01-03','2022-07-01','2023-01-03','2023-07-03','2024-01-02','2024-07-01','2025-01-02','2025-07-01'):
    a=d2(y); b=min(a+373,n-1); st=range(0,40,4); h3=play(F3,a,b,st); h6=play(F6,a,b,st)
    q=a; ix=pool(min(q,n-1)); 
    ix2=pool(b); ix2=ix2[np.isfinite(R[a-252:b][:,ix2]).mean(0)>.95]; gs=cut(ix2,tree(ix2,a,b),300); m=SP[b]/SP[a]-1; T_=np.array([tot(g,a,b) for g in gs]); w=np.where(T_>m)[0]; l=np.where(T_<=m)[0]; H=[];N=[]
    for i in range(5):
        k=min(56,len(w)); s=np.r_[rng.choice(w,k,False),rng.choice(l,min(44,len(l)),False)]; H.append(play(mk([(a,[gs[j] for j in s])]),a,b,range(0,40,8))[4]); s=rng.choice(len(gs),100,False); N.append(play(mk([(a,[gs[j] for j in s])]),a,b,range(0,40,8))[4])
    print(y,'SPY %.0f%%'%(h3[5]*100),'honest %.0f / %.0f'%(h3[4]*100,h6[4]*100),'hindsight %.0f'%(np.mean(H)*100),'no lean %.0f'%(np.mean(N)*100),'share of groups that beat SPY %.2f'%(T_>m).mean(),flush=True)
