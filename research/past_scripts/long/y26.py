import sys,os; sys.path.insert(0,'/home/claude/ai-fund-tracker'); os.chdir('/home/claude/ai-fund-tracker')
import numpy as np,pandas as pd,pickle
from collector import trends as T, market, common
import datetime as dt
T.START_MONEY=10000.
tops=T.topics(); bench=market.total_returns({"SPY","QQQ"}); lv=T.levels({s for t in tops for s in t["main"]})
first=min(min(b) for b in lv.values()); days=[d for d in sorted(bench["SPY"]) if d>=first and common.is_trading_day(dt.date.fromisoformat(d))]
px=T.grid(lv,days); b={s:T._filled(a) for s,a in T.grid(bench,days).items()}; ready=T.newest_ready(px,len(days)); print('through',days[ready])
ret=T.topic_returns(tops,px,len(days)); sr=np.concatenate([[0],b["SPY"][1:]/b["SPY"][:-1]-1]); sc,f,l=T.score(ret[:ready+1],sr[:ready+1])
def run(d0,d1=None):
    rows=[]
    for d in days:
        if d<d0 or d>days[ready]: continue
        k=d+'T23:30:00Z'
        rows+=[{"date":d,"known_at":k,"action":a,"topic":n,"reason":w,"score":round(float(s),4),"stocks":" ".join(ks)} for a,n,w,s,ks in T.decide(d,days,tops,sc,f,l,rows,px,b["SPY"])]
    return rows,T.replay(rows,days,px,b["SPY"],days[ready])
if __name__=='__main__':
    rows,(spots,closed,path,wait)=run('2025-12-31'); i0=days.index(path[0][0]); print(path[0],path[-1],'SPY',b["SPY"][ready]/b["SPY"][i0]-1,'QQQ',b["QQQ"][ready]/b["QQQ"][i0]-1,'avg topic',np.prod(1+ret[i0+1:ready+1].mean(axis=1))-1)
    v=np.array([x[1] for x in path]); dd=v/np.maximum.accumulate(v)-1; print('drop',dd.min(),path[dd.argmin()][0],'peak',path[v.argmax()])
    area={t['topic']:t['area'] for t in tops}
    for c in sorted(closed,key=lambda c:(c['bought'],c['sold'])): print(c['bought'],c['sold'],c['topic'],'|',area[c['topic']],'| %.1f spy %.1f |'%(c['ret'],c['spy']),c['reason'],c['days'])
    for p in spots: print('HELD' if p['topic'] else 'SPY',p['topic'],days[p['at']],'%.0f -> %.0f %.1f%%'%(p['cash'],p['worth'],(p['worth']/p['cash']-1)*100))
    for m in range(1,13):
        z=[x for x in path if x[0][:7]=='2026-%02d'%m]; print(z[-1][0],round(z[-1][1]))
    print(len(closed),np.mean([c['ret']>0 for c in closed]),np.mean([c['ret']>c['spy'] for c in closed]))
    print('starts',[(d,round((lambda r:r[1][2][-1][1]/r[1][2][0][1]*100-100)(run(d)))) for d in days[i0-1:i0+20:4]])
    pickle.dump((rows,spots,closed,path,b,days,ready),open('/tmp/y26.pkl','wb'))
