exec(open('wt.py').read().split("# does it order")[0])
base3=pickle.load(open('wt.pkl','rb'))[0]; K=pickle.load(open('wt2.pkl','rb')); g=lambda p,b=0:((p[-1])**(252/(len(p)-1))-1)*100
print('now %.1f'%g(base3))
# readers must jump on the days around big price moves, or the dates are misaligned
x=W['week vs quarter']; ar=np.abs(r); C=[]
for k in(-10,-5,0,2,3,5,10):
    o=[np.corrcoef(pd.Series(x[t+k,j]).rank(),pd.Series(ar[t,j]).rank())[0,1] for t in range(A+20,Z-20,15) for j in[G[t]&np.isfinite(x[t+k])&np.isfinite(ar[t])]]; C.append((k,round(np.mean(o)*100,1)))
print('link between a big move today and readers seen k days later',C)
o=[]
for s in range(8):
    g_=np.random.default_rng(s); z=g_.normal(size=(1,m))*0+0; b=np.zeros((len(cal),m),np.float32); cur=g_.normal(size=m)
    for t in range(len(cal)): 
        if t%5==0: cur=.9*cur+.436*g_.normal(size=m)
        b[t]=cur
    o.append(g(account(L+[f(b,has)]))); print(' random 4th team %.1f'%o[-1],flush=True)
print('random avg %.1f'%np.mean(o),'wiki 4th teams',{k:round(g(p),1) for k,p in K.items() if '4th' in k})
