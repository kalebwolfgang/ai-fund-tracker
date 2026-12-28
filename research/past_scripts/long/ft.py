import numpy as np,pandas as pd,pickle,itertools
def conds(D):
    g=D.groupby('date'); rk=lambda c:g[c].rank(pct=True); q={}
    for k in('a21','a63','a126','a250','z126'): q[f'top third {k}']=rk(k)>.67; q[f'top tenth {k}']=rk(k)>.9
    q['ahead 10+ 6mo']=D.a126>.10; q['ahead 5+ 3mo']=D.a63>.05; q['ahead 10+ 3mo']=D.a63>.10
    q['flocking up (tied tighter now)']=rk('coh_up')>.67; q['new flock (loose last year, tight now)']=rk('coh_new')>.67; q['old flock']=rk('coh_new')<.33; q['very tight']=rk('coh')>.67; q['loose']=rk('coh')<.33
    q['wide: 80%+ of members ahead']=D.br63>=.8; q['all members ahead']=D.br63>=.99; q['narrow: under 70% ahead']=D.br63<.7; q['wide this month']=D.br21>=.7
    q['steady days']=rk('steady')>.67; q['jolt']=D.jolt>3; q['no jolt']=D.jolt<2.5; q['ahead on down days']=D.down>0; q['ahead on up days']=D.up>0
    q['calm type']=rk('beta')<.5; q['bouncy type']=rk('beta')>.5; q['comeback: behind before']=D.old<-.03; q['led before too']=D.old>.03; q['waking up']=D.wake>1.15; q['settling down']=D.wake<.9; q['dip this week']=D.a5<-.01; q['pop this week']=D.a5>.01; q['cooling this month']=D.a21<0; q['speeding up']=D.a21*3>D.a63
    q['market slump']=D.mk200<0; q['market fine']=D.mk200>=0; q['market 5%+ off high']=D.slump<-.05
    return {k:np.asarray(v,bool) for k,v in q.items()}
def ev(D,mask,H,cost=.002,key='a126',top=5):
    d=D.date.values; ok=mask&np.isfinite(D[f'f{H}'].values); x=D[ok]; 
    if top: x=x.sort_values(['date',key],ascending=[True,False]).groupby('date').head(top)
    s=(x.groupby('date')[f'f{H}'].mean()-cost); return s
def summ(s,all_,H,step=21):
    z=s.reindex(all_); live=z.notna().mean(); m=s.mean(); n=len(s)*step/H; return m*100*21/H, m/s.std()*np.sqrt(max(n,1)) if len(s)>5 else 0, live,(s>0).mean()
if __name__=='__main__':
    P={k:pickle.load(open(f'F_{k}.pkl','rb')) for k in('SP','NQ','KB')}; Q={k:conds(v) for k,v in P.items()}
    for H in(21,63):
        print('\nHOLD',H,'days: extra % a month over the average stock, t, [all groups passing, no top-5 cut]'); R=[]
        for c in Q['SP']:
            r=[c]
            for k in P: s=ev(P[k],Q[k][c],H,0,top=None); a=P[k][P[k][f'f{H}'].notna()].date.unique(); u=summ(s,a,H); r+=[round(u[0],2),round(u[1],1)]
            R.append(r)
        print(pd.DataFrame(R,columns='signal SP t NQ t KB t'.split()).to_string(index=False))
