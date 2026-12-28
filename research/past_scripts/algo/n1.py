from o1 import *
def newbed():
    import sim8 as s
    F={k:np.array(s.F[s.fi[k]],np.float32) for k in 'score fits l21 l63 l126 l252 swing g200 g50 off63 brspy medlead volr smooth macdh'.split()}; F['vol']=np.array(s.F[s.fi['vol21']],np.float32)
    d=dict(kind='NEW',cal=[int(x.replace('-','')) for x in s.cal],F=F,live=None,LV=s.LV,SP=s.SP,q0=s.q0,first=s.first,MEM=s.MEM,ML=s.ML,gvi=s.gvi.astype(np.int64),OV=s.OV.astype(np.float32)); return d
def thr(Sold,c): return tuple(np.mean([[np.quantile(z,c['bq']),np.quantile(z,c['sq'])] for z in Sold],0))
def zof(d,S): z=S[:,::5]; return z[np.isfinite(d['F']['l252'][:,::5])]
if __name__=='__main__':
    s=int(sys.argv[1]); R=pickle.load(open(f'o1_{s}.pkl','rb'))[2:] if s else pickle.load(open('o1_0.pkl','rb'))[:2]
    ind,spb,nw=bed('old_IND.pkl'),bed('old_SP.pkl'),newbed(); PI,PS,PN=parts(ind),parts(spb),parts(nw); at=lambda x:int(np.searchsorted(nw['cal'],x)); D=[(at(20200102),at(20231229)),(at(20231229),len(nw['cal'])-1)]; o=[]
    for i,c,_ in R:
        th=(.6,.4) if s==0 else thr([zof(ind,score(PI,c)),zof(spb,score(PS,c))],c); S=score(PN,c); o.append(np.array([runb(nw,S,c,a,b,th) for a,b in D]))
    pickle.dump(np.array(o),open(f'n1_{s}.pkl','wb'))
    if s==0: print(np.array(o).round(2))
