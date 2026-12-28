import sys; sys.argv=['x']; sys.path.insert(0,'/home/claude/split')
from base import *
ARE={'Software':'Software and AI','Hardware':'Optics and parts','Travel':'Travel','Freight':'Freight'}
big=dict(FITB=1,MTB=1,HBAN=1,CFG=1,KEY=1,RF=1,FCNCA=1,PNFP=1)
AS='EWBC CATY HOPE HAFC PFBC MCBS'.split(); ISL='BPOP FBP OFG BOH FHB CPF'.split(); SP='AX TBBK CUBI LOB CCB TFIN NEWT ESQ NBN WAL MCB'.split()
DEV='BLX IFS TBCG BANDHAN GENTERA MBB'.split(); EU='TPEIR NTB'.split()
ST=dict(WTFC='IL',UMBF='MO',ONB='IN',COLB='WA',FNB='PA',ASB='WI',HWC='MS',FULT='PA',FFBC='OH',BANC='CA')
REG={}
for k,v in {'Banks in the South':'AL AR FL GA LA MS NC SC TN','Banks in Virginia, Kentucky and nearby':'KY VA WV MD','Banks in Texas and Oklahoma':'TX OK','Banks in the Midwest':'IL IN KS MO MI OH WI','Banks in New England':'MA ME CT RI','Banks in New York, New Jersey and Pennsylvania':'NY NJ PA DE','Banks in the West':'CA CO MT NV UT WA AK'}.items():
    for s in v.split(): REG[s]=k
def bank(s):
    t=s['ticker']
    for l,n in((big,'Large regional banks'),(AS,'Asian American banks'),(ISL,'Puerto Rico and Hawaii banks'),(SP,'Online and specialty lending banks'),(DEV,'Banks in Asia and developing countries'),(EU,'Banks in Europe and Canada')):
        if t in l: return n
    return REG[ST.get(t) or P[s['id']]['state']]
def load(verbose=False):
    A={}; dup=[]
    import glob
    for f in sorted(glob.glob('/home/claude/split/a*.txt')):
        for l in open(f):
            l=l.strip()
            if not l or l[0]=='#': continue
            h,n=l.rsplit(':',1); a,t=h.split(' > '); 
            for i in n.split():
                i=int(i)
                if i in A and A[i]!=(a,t): dup.append((i,S[i]['ticker'],A[i],(a,t),f[-7:]))
                A[i]=(a,t)
    for i,s in enumerate(S):
        if s['trend']=='Regional banks' and i not in A: A[i]=('Money',bank(s))
    keep=[i for i in range(len(S)) if i not in A]
    for i in keep: A[i]=(S[i]['area'],S[i]['trend'])
    return A,keep,dup
if __name__=='__main__':
    A,keep,dup=load()
    BIG={r for r in re.findall(r'^## (.*) \(\d+\)',''.join(open('p%02d.txt'%i).read() for i in range(17)),re.M)}
    print('MISSED:',[(i,S[i]['ticker'],S[i]['trend']) for i in keep if S[i]['trend'] in BIG])
    print('DUP'); [print(' ',*d) for d in dup]
    T=collections.defaultdict(list)
    for i,x in A.items(): T[x].append(i)
    ar=collections.defaultdict(set)
    for (a,t) in T: ar[t].add(a)
    print('AREA CLASH',{t:a for t,a in ar.items() if len(a)>1})
    print(len(T),'trends')
    for (a,t),v in sorted(T.items(),key=lambda z:z[0]):
        us=[i for i in v if S[i]['ticker'] and ' ' not in S[i]['ticker']]
        print(a,'|',t,len(v),len(us),'' if len(us)>=3 and len(v)>=5 else '<<<')
