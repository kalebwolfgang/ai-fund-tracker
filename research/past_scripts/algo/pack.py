from f1 import *
import lzma,io
O_='/home/claude/ai-fund-tracker/research/data/'
def save(n,**k):
    b=io.BytesIO(); np.savez(b,**k); z=lzma.compress(b.getvalue(),preset=6); open(O_+n+'.npz.xz','wb').write(z); print(n,round(len(z)/1e6,1),'MB',flush=True)
c_,_,C_,_,V_,R_x=pickle.load(open('px.pkl','rb')); ix=np.load('sml_base.npz')['ix']
i16=lambda x,s:np.where(np.isfinite(x),np.clip(np.round(x*s),-32000,32000),-32768).astype(np.int16)
C_,V_,R_x=C_[:,ix],V_[:,ix],R_x[:,ix]
save('prices',dates=np.array(cal),stocks=np.array(S_),log_return=i16(np.log1p(np.clip(R_x.astype(float),-.79,3.9)),2e4),log_close=i16(np.log(np.where(C_>0,C_,np.nan)),2200),log_dollars=i16(np.log(np.where(C_*V_>0,C_*V_,np.nan)),1200),spy=spr)
save('signals',buyable=np.packbits(U,axis=1),strength=i16(np.where(U,SIG,np.nan),3e4 if np.nanmax(np.abs(SIG[U]))<1.06 else 1e4),news=i16(np.where(U,NEW,np.nan),3e4 if np.nanmax(np.abs(NEW[U]))<1.06 else 1e4)); print('ranges',np.nanmax(np.abs(SIG[U])),np.nanmax(np.abs(NEW[U])))
nz=np.load('news2.npz'); from scipy import sparse
h,d=[sparse.csr_matrix(np.nan_to_num(nz[k])) for k in('HN','DN')]; print('news',nz['HN'].dtype,h.nnz,d.nnz); save('news_mentions',h_data=h.data.astype(np.float32),h_ind=h.indices,h_ptr=h.indptr,d_data=d.data.astype(np.float32),d_ind=d.indices,d_ptr=d.indptr)
save('managers',months=np.array([str(x) for x in months]),most_holders=mx.astype(np.float32),**{k:x.astype(np.float32) for k,x in A2.items()})
np.savez('final_teams.npz',*teams(3,3))
