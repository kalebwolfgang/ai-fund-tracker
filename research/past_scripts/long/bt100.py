import collections
exec(open('/home/claude/long/nx1.py').read().split("if __name__")[0])
sys.path.insert(0,'/home/claude/topics'); os.chdir('/home/claude/topics'); from fin import F,L,SU,SF
rows=json.load(open('rows.json')); area={r_[1]:r_[0] for r_ in rows}
use={r_[1]:[x for x in F[r_[1]]['main'] if x in rT.columns] for r_ in rows}
X=pd.DataFrame({n:rT[m_].clip(-.5,1).mean(axis=1) for n,m_ in use.items()}).fillna(0); P=(1+X).cumprod(); order=(P.iloc[-1]/P.iloc[-127]).sort_values().index
os.chdir('/home/claude/long'); V=pd.concat([vote(X[list(b)],'') for b in(order[::2],order[1::2])],axis=1)[X.columns]
pickle.dump((X,km,V,area,use),open('/tmp/v100.pkl','wb'))
