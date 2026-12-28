import sys,os; sys.path[:0]=['/home/claude/long','/home/claude/news']; import io,contextlib
with contextlib.redirect_stdout(io.StringIO()):
    from y26 import *
VAL={s:T._filled(a) for s,a in px.items()}; SPY=b["SPY"]; names=[t['topic'] for t in tops]; AREA=[t['area'] for t in tops]
START0=next(i for i in range(len(days)) if days[i]>='2025-07-01')
def sim(exit_rule=None,start=START0,sell_under=.40,spots=12,buy_ok=None,cool=5,score=None,half=None,log=False,cost=.0015,end=None):
    """Same buys as the live account. exit_rule(i,j,gain,peakgain,heldsince)->reason or None, asked every day about each holding."""
    S=sc if score is None else score; end=ready if end is None else end
    cash=[1000.]*spots; at=[start+1]*spots; top=[None]*spots; stk=[None]*spots; pk=[0.]*spots; hf=[False]*spots; side=[0.]*spots; tr=[]; last={}; path=[]
    pend=[]
    def g(k,t): return np.mean([VAL[s][t]/VAL[s][at[k]] for s in stk[k]]) if top[k] is not None else SPY[t]/SPY[at[k]]
    for i in range(start,end+1):
        # trades decided yesterday fill at today's close
        if pend:
            for a,j,k,why in pend:
                if a=='s':
                    G=g(k,i); tr.append((names[j],days[at[k]],days[i],G*(1-cost)**2-1,SPY[i]/SPY[at[k]]-1,why,i-at[k],pk[k])); cash[k]=cash[k]*G*(1-cost); top[k]=None; at[k]=i; last[j]=i; pk[k]=0
            for a,j,k,why in pend:
                if a=='b':
                    e=[q for q in range(spots) if top[q] is None]
                    if not e: continue
                    q=e[0]; st=[s for s in tops[j]['main'] if s in VAL and np.isfinite(VAL[s][i])]
                    cash[q]=cash[q]*g(q,i)*(1-cost); top[q]=j; at[q]=i; stk[q]=st; pk[q]=0.
            pend=[]
        path.append(sum(cash[k]*g(k,i) for k in range(spots)) if i>start else spots*1000.)
        if i==end: break
        held=set(); sold=set()
        for k in range(spots):
            j=top[k]
            if j is None: continue
            G=g(k,i)-1; pk[k]=max(pk[k],G)
            why='score' if S[i,j]<sell_under-1e-9 else (exit_rule(i,j,G,pk[k],at[k]) if exit_rule else None)
            if why: pend.append(('s',j,k,why)); sold.add(j)
            else: held.add(j)
        cnt={}; 
        for j in held: cnt[AREA[j]]=cnt.get(AREA[j],0)+1
        for j in sorted(range(len(names)),key=lambda j:(-round(S[i,j],4),-l[i,j],names[j])):
            if len(held)>=spots or S[i,j]<.6-1e-9: break
            if not f[i,j] or j in held or j in sold or i-last.get(j,-99)<cool or cnt.get(AREA[j],0)>=4: continue
            if buy_ok is not None and not buy_ok(i,j): continue
            pend.append(('b',j,None,'')); held.add(j); cnt[AREA[j]]=cnt.get(AREA[j],0)+1
    p=np.array(path); dd=(p/np.maximum.accumulate(p)-1).min(); op=[(names[top[k]],days[at[k]],g(k,end)-1) for k in range(spots) if top[k] is not None]
    return dict(ret=p[-1]/p[0]-1,dd=dd,tr=tr,open=op,path=p,spy=SPY[end]/SPY[start+1]-1)
cap=lambda c:(lambda i,j,G,P,a:'cap' if G>=c else None)
def trail(s,after=0.): return lambda i,j,G,P,a:'trail' if P>=after and (1+G)<(1+P)*(1-s) else None
if __name__=='__main__':
    for lab,r in {'now (+30%)':cap(.3),'+20':cap(.2),'+40':cap(.4),'+50':cap(.5),'+75':cap(.75),'+100':cap(1.),'no cap':None,'trail 10':trail(.1),'trail 15':trail(.15),'trail 20':trail(.2),'trail15 after 30':trail(.15,.3),'trail10 after 30':trail(.1,.3)}.items():
        a=[sim(r,START0+k) for k in range(0,130,10)]; print(f'{lab:18s}',[round(x['ret']*100) for x in a[:1]],'SPY %.0f'%(a[0]['spy']*100),'dd %.0f'%(a[0]['dd']*100),'avg of 13 starts %.0f'%np.mean([x['ret']*100 for x in a]),'trades',len(a[0]['tr']))
    print('2026 only',{k:round(sim(r,days.index('2025-12-31'))['ret']*100) for k,r in {'cap30':cap(.3),'none':None,'trail15':trail(.15,.3)}.items()})
