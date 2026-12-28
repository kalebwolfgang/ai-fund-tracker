from h1 import *
mg=names_.index; B0=dict(style='equal',w=[1]*20,basew=2.,buyq=.95,sellq=.4,cap=.5,trail=1.,maxhold=9999,spots=12,fits=True,mkt=-1,szp=0.,bonus=0,pow=.3,pairs=[])
P0=['ahead 20+ 12mo','ahead 20+ 6mo','swing>1','swing>1.5','line>200d']
V={'LEADERS (price only)':P0,'+ pullback':P0+['pullback 5-15%'],'+ funds selling':P0+['funds selling most'],'+ both':P0+['pullback 5-15%','funds selling most'],'+ both, not calm':P0+['pullback 5-15%','funds selling most','getting wilder']}
nob=~(A[mg('name drops up 7d')]>0)
import w2
def two(lab,c,S=None,**o):
    r=[]
    for a,b in((D0,D1),(E0,E1)):
        P,nn=paths(c,a,b,S=S,**o); m=SP[a:b+1]; e=np.array([ex(p,m)+(dd(p),) for p in P]).mean(0); r.append('%+5.1f IR %+.2f dd %.0f n%.0f'%(*e,nn))
    print(f'{lab:52s}',' | '.join(r))
if __name__=='__main__':
    print('extra points a year: early | later')
    for k,v in V.items():
        c=dict(B0,checks=[mg(x) for x in v]); two(k,c)
    c=dict(B0,checks=[mg(x) for x in V['+ both']])
    for kw in({'cap':.3},{'cap':9.},{'trail':.2},{'trail':.25},{'maxhold':126},{'maxhold':63},{'buyq':.9},{'buyq':.97},{'sellq':.2},{'sellq':.6},{'spots':8},{'spots':16},{'szp':3.},{'fits':False},{'basew':1.},{'basew':0.},{'basew':4.}): two('  + both, '+str(kw),c,**kw)
    S=make(c); S2=np.where(nob|False,S,S-.15); two('  + both, skip loud weeks (name drops)',c,S=S2)
