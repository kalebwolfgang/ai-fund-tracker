from us import *
FIX={106:'ASM.AS',1016:'UMI.BR',1811:'CTEC.L',2120:'NANO.PA',2632:'EMR.AX',2656:'AAL.L',2701:'MIN.AX',2911:'SM.PS',2970:'OR.PA',3079:'DG.PA',3239:'ORA.PA',1780:'ROG.SW',115:'084370.KQ',135:'095610.KQ',157:'095340.KQ',304:'101490.KQ',683:'002261.SZ',1880:None,402:'126340.KQ',1417:'058610.KQ',1427:'388720.KQ',1320:'099320.KQ',1331:'189300.KQ',1545:'1333.HK',72:'603986.SS',322:'000988.SZ',669:'000682.SZ',1043:'688147.SS',2640:'IAU.TO',2562:'EQNR',1779:'RICHT.BD',600:'PRESIGHT.AE',3223:'EAND.AE'}
SK={2899,2374,1465,1430,1435,1470}
import pickle
K,days,px,*_=pickle.load(open('/tmp/now.pkl','rb'))
W={}
for i,s in enumerate(S):
    if i in SK: continue
    u=ussym(i)
    if u and u in px and i not in FIX: continue
    if u and len(u)<=5 and not(len(u)==5 and u[-1] in 'FY') : W[i]=u.replace('/','-'); continue
    if i in FIX: 
        if FIX[i]: W[i]=FIX[i]
        continue
    y=(P.get(s['id']) or {}).get('y')
    if y: W[i]=y
W[1880]='FISV'
json.dump(W,open('/tmp/want.json','w')); print(len(W),list(W.items())[:20])
