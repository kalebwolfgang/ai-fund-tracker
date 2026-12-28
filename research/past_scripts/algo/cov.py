from z3h import *
import sim8 as s
a,b=nw['first'][-2],nw['first'][-1]; own={s.sy[x] for x in np.unique(nw['MEM'][a:b]) if x>=0}; print('latest: stocks',len(own),'groups',b-a,'avg groups/qtr',len(s.G)/len(nw['q0']))
T_={'big banks':'JPM BAC WFC C USB PNC TFC','regional banks':'FITB HBAN RF KEY CFG MTB ZION CMA WAL','oil':'XOM CVX COP EOG OXY DVN SLB HAL','gold':'NEM GOLD AEM KGC WPM FNV','steel/copper':'NUE STLD FCX CLF SCCO AA','homebuilders':'DHI LEN PHM TOL NVR KBH','retail':'WMT COST TGT HD LOW TJX ROST DG','restaurants':'MCD SBUX CMG YUM DRI DPZ','food/drink':'KO PEP GIS KHC MDLZ HSY STZ','household':'PG CL KMB CLX CHD','tobacco':'MO PM BTI','airlines/cruise':'DAL UAL LUV AAL CCL RCL','hotels/casinos':'MAR HLT LVS MGM WYNN','utilities':'DUK SO D AEP EXC XEL','insurers':'PGR ALL TRV CB AIG','REITs':'PLD SPG O AVB PSA','telecom':'T VZ TMUS CMCSA','autos':'F GM TSLA','rail/truck':'UNP CSX NSC ODFL','chemicals':'LIN DOW APD SHW','media':'DIS NFLX WBD'}
for k,v in T_.items(): v=v.split(); m=[x for x in v if x not in own]; print(f'{k:16s} {len(v)-len(m)}/{len(v)} missing',m)
# whole US market: 49 industries
c=np.array(ind['cal']); print('industries through',c[-1],'live in last year',ind['live'][:,-1].sum()); B=P['I']['base']; ok=(np.nan_to_num(ind['F']['fits'])>0)&(B>=.6); X=~(B>=.4)
for lab,x,y in(('2020-23',20200102,20231229),('2024 on',20231229,c[-1])):
    i,j=at(ind,x),at(ind,y); r=rn(ind,B,ok,X,i,j,starts=range(0,40,4)); m=ind['SP'][i:j+1]; ew=np.cumprod(1+np.nanmean(np.diff(ind['LV'][i:j+1],axis=0)/ind['LV'][i:j],1)); print(lab,'score extra/yr %.1f IR %.2f drop %.0f trades %.0f'%tuple(r),'market x%.2f avg industry x%.2f'%(m[-1]/m[0],ew[-1]))
import pickle as pk
B0=pk.load(open('/tmp/swb.pkl','rb')); I=sorted([x for x in B0 if x[0]=='IND'],key=lambda x:x[1]); print(list(I[-1][3].columns)[:49])
