# daily news per company: headline (C) and name drop (M), by outlet, as sparse rows
import pickle,glob,numpy as np,pandas as pd,sys; sys.path.insert(0,'/home/claude/news')
Z=pickle.load(open('/home/claude/news/agg.pkl','rb')); canon=Z['canon']; ei={e:i for i,e in enumerate(Z['ents'])}; oi={o:i for i,o in enumerate(Z['outs'])}; di={d.strftime('%Y%m%d'):i for i,d in enumerate(Z['days'])}
A=[]
for f in sorted(glob.glob('/home/claude/news/p_*.pkl')):
    H,M,K,N,ex=pickle.load(open(f,'rb')); h={}
    for (d,e,o),v in M.items():
        if d in di: A.append((di[d],ei[e],oi[o],H.get((d,e,o),0),v-H.get((d,e,o),0)))
A=np.array(A,np.int32); np.save('nd.npy',A); print(A.shape,A[:,3].sum(),A[:,4].sum())
