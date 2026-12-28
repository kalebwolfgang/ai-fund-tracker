import os,sys; src=open('/home/claude/an/tl3.py').read().split("exec(")[0]; exec(src)   # C: 13 fund groups 2004-2026
os.chdir('/home/claude/long'); sys.path.insert(0,'.')
exec(open('a6.py').read().split("if __name__=='__main__'")[0]); from a1 import feats
A=pickle.load(open('A.pkl','rb'))
# market: true daily market to Aug 2025, SPY after
mkt=A[1]; mkt.index=pd.to_datetime(mkt.index.astype(str)); sp_=pd.read_csv('/home/claude/ai-fund-tracker/data/benchmarks/SPY.csv').set_index('date').nav; 
import subprocess
E_=pickle.load(open('E.pkl','rb')) if os.path.exists('E.pkl') else None
spy=E_.SPY; spy.index=pd.to_datetime(spy.index); sr=spy.pct_change(); mm=mkt.reindex(C.index); mm=mm.where(mm.notna(),sr.reindex(C.index)); print('missing market days',int(mm['2010':].isna().sum())); mm=mm.fillna(0)
r=C.pct_change(fill_method=None); r=r[r.index>='2008-01-01']; mm=mm.reindex(r.index); r.index=mm.index=r.index.strftime('%Y%m%d').astype(int)
def exam(r,mm,DEC,start,offs=(0,1,2,3,4),caps=(3,),fams=FAM,label=''):
    c,nt,x,R,P,z=feats(r,mm)
    for cap in caps:
        res={}
        for k,n in fams.items():
            es=[];
            for o in offs:
                B=Bed(r,mm,c,x,R,z,[(start,20991231)],start=max(260,int((r.index<start).sum())),off=o); _,p=B.run(famrules(B,n,cap),path=True); es.append(p.mean(0)); L=min(map(len,es)); 
            res[k]=(np.mean([e[:L] for e in es],axis=0),B.mk[:L],B.d[:L]); st(*res[k][:2],f'{label} {k}, max {cap}',DEC,res[k][2])
        e=np.mean([res[k][0] for k in('slump leader','quiet comeback','quiet loner') if k in res],axis=0); st(e,B.mk[:L],f'{label} POOL, max {cap}',DEC,B.d[:L])
    return c,x,R,z
print('=== THEME FUNDS'); c,x,R,z=exam(r,mm,[(2012,2015),(2015,2018),(2018,2021),(2021,2024),(2024,2027)],20120101,caps=(3,5))
print({g:str(r[g].first_valid_index()) for g in r})
