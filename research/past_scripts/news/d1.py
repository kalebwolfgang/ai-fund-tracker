from day import *
R21,a21,e21=sig('n',30); R7,a7,e7=sig('n',7); 
pd.set_option('display.width',250)
for n in('Memory chips','Finding weak spots','Firewalls','Quantum computers','Optical transceivers','AI cloud renters','Small reactors'):
    j=names.index(n); q=[next(i for i in range(len(days)) if days[i]>=f'{y}-{m:02d}-01') for y,m in[(2025,m) for m in range(3,13)]+[(2026,m) for m in range(1,13)]]+[ready]
    P=np.cumprod(1+ret[:ready+1,j]); print(n,'| month price stories(30d) times-usual:',['%s %.1f %d %.1fx'%(days[i][2:7],P[i]/P[0],a21[i,j],R21[i,j]) for i in q])
# events: every day a topic is "on" or already up 30 from first turning on
X=np.cumsum(np.log1p(ret[:ready+1])-np.log1p(sr[:ready+1])[:,None],0); n=ready+1
def ev(lab,m,h=(5,21,63),ref=None):
    o=f'{lab:44s} n{int(m[START0:].sum()):6d}'
    for H in h:
        fw=np.full_like(X,np.nan); fw[:-H-1]=X[H+1:]-X[1:-H]; f_=np.where(m,fw,np.nan)[START0:]; 
        with np.errstate(all='ignore'): mo=np.nanmean(f_,1); 
        if ref is not None: mo=mo-np.nanmean(np.where(ref,fw,np.nan)[START0:],1)
        ok=np.isfinite(mo); v=f_[np.isfinite(f_)]; o+=f' | {H}d {mo[ok].mean()*100:+5.1f} (t{mo[ok].mean()/mo[ok].std()*np.sqrt(ok.sum()/H):4.1f}) beat {np.mean(v>0)*100:.0f}%'
    if m[START0:].sum()>60: print(o)
up=np.zeros_like(X,bool); price=np.cumsum(np.log1p(ret[:n]),0); up[63:]=(np.expm1(price[63:]-price[:-63])>.3)
on=(sc[:n]>=.6)&f[:n]; quietcusp=(sc[:n]<.6)&(sc[:n]>=.25)&f[:n]; allm=np.ones_like(on)
for lab,ref in {'every topic':allm,'on (60+)':on,'up 30%+ in 3 months':up,'on and up 30%+':on&up,'on the cusp (25-60)':quietcusp}.items():
    print('\n##',lab); ev('all of them vs SPY',ref)
    for s_ in('all','big','stock sites'):
        for w in(7,30):
            r,a,e=sig('n',w,sel=s_); r=r[:n]; e=e[:n]; cov=e>=2
            ev(f'{s_} {w}d quiet (<.8x)',ref&cov&(r<.8),ref=ref); ev(f'{s_} {w}d 1.5x+',ref&cov&(r>=1.5),ref=ref); ev(f'{s_} {w}d 2x+',ref&cov&(r>=2),ref=ref)
    for c_ in('hype','doubt','bad','shortage','pitch'):
        z=share(c_,30)[:n]; t_=np.nanquantile(z[START0:],.8,axis=0); ev(f'30d lots of {c_} words',ref&(z>t_),ref=ref); r,a,e=sig(c_,30); ev(f'30d {c_} stories 2x+ usual',ref&(r[:n]>=2)&(a[:n]>=4),ref=ref)
