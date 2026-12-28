exec(open('a2.py').read().split("if __name__")[0]); sys.argv+=['']
X,m,c,nt,x,R,P,z=pickle.load(open('A.pkl','rb')); B=Bed(X,m,c,x,R,z,ER); nms=B.names
ru=allrules(len(c),nt,len(B.xn),caps=(5,)); t=time.time(); o=B.run(ru); print('rules',len(ru),'sec %.0f'%(time.time()-t)); ru=np.array(ru)
yr=o[:,:,0]*5200; al=o[:,:,5]*5200; ta=o[:,:,6]; ok=(o[:,:,3]>.8).all(1); print('usable',ok.sum()); print('median risk-adj/yr by era',np.median(al[ok],0).round(2),'tilt',np.median(o[ok][:,:,4],0).round(2))
rr=ru[ok]; a=al[ok]; F=[]
for k in range(len(c)):
    h=(rr[:,:3]==k).any(1); d=a[h].mean(0)-a[~h].mean(0); F.append((nms[k],*d.round(2),round(d.min(),2),round(o[ok][h][:,:,4].mean(),2)))
F=pd.DataFrame(F,columns='what e29 e63 e95 e10 worst tilt'.split()).sort_values('worst',ascending=False); print('LIFT IN RISK-ADJUSTED POINTS A YEAR'); print(F.head(16).to_string(index=False)); print(F.tail(12).to_string(index=False))
print('EXITS',*[(B.xn[k],a[rr[:,3]==k].mean(0).round(2).tolist()) for k in range(len(B.xn))],sep='\n ')
w=np.where(ok,ta.min(1),-9); wy=np.where(ok,yr.min(1),-99); top=np.argsort(-w)
print('BEST BY WORST ERA (risk-adjusted t)'); 
for i in top[:14]: print('extra',yr[i].round(1),'riskadj',al[i].round(1),'t',ta[i].round(1),'tilt',o[i,3,4].round(2),'tr/yr %.0f held %.1f'%(o[i,3,2],o[i,3,3]),B.nm(ru[i]))
print('how many have every era t>1:',(w>1).sum(),'>0.8:',(w>.8).sum())
# luck: slide each condition set against returns by a big random offset (keeps every habit of signals and markets, breaks the link)
rng=np.random.default_rng(1); best=[]; cnt=[]
sub=ru[ok]
for r_ in range(20):
    k=int(rng.integers(300,B.W-300)); pm=rng.permutation(B.N); ro=B.ret,B.mk; ex=B.ret-B.mk[:,None]; e2=np.roll(ex,k,axis=0)[:,pm]; B.ret=np.ascontiguousarray((e2+B.mk[:,None]).astype(np.float32)); o2=B.run(sub); B.ret,B.mk=ro; w2=np.where((o2[:,:,3]>.5).all(1),o2[:,:,6].min(1),-9); best.append(w2.max()); cnt.append((w2>.8).sum())
print('LUCK: best worst-era t in scrambled worlds',np.round(sorted(best),2),'real',w.max().round(2),'| count>0.8 scrambled',sorted(cnt))
pickle.dump((ru,o,top,nms,B.xn),open('A3.pkl','wb'))
