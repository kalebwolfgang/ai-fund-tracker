import sys; sys.path.insert(0,'/home/claude/out'); import gm,glob,re
exec(open('gt.py').read().split("lr=np.log1p")[0])
Db=pd.concat([pd.read_csv(x,dtype={'mod':str,'award':str},usecols=['who','day','agency','award','mod','usd','ceiling']) for x in sorted(glob.glob(gm.D+'gov_contracts_*_big.csv.xz'))]); mp={x:gm.tick(x) for x in Db.who.dropna().unique()}; nz=lambda s:re.sub(r'[-./]','',str(s)); sjx={nz(s):j for j,s in enumerate(S_)}; Db['j']=Db.who.map(mp).map(lambda t:sjx.get(nz(t),-1)); Db=Db[(Db.j>=0)&(Db['mod'].isin(['0','P00000'])|Db['mod'].isna())]
Db['c']=np.where((Db.ceiling>2e10)|(Db.usd<1e6),np.nan,Db.ceiling); Db=Db[Db.c>0]; print('real new contracts',len(Db),'stocks',Db.j.nunique()); dodb=Db.agency.str.contains('Defense|War',na=False)
c_,_,C_,_,V_,_=pickle.load(open('px.pkl','rb')); ix=np.load('sml_base.npz')['ix']; dv=np.maximum(pd.DataFrame(np.nan_to_num(C_[:,ix[JJ]]*V_[:,ix[JJ]])).rolling(126,min_periods=60).median().values,1e6); del C_,V_
days=pd.date_range('2017-10-01','2026-12-31'); jj={j:i for i,j in enumerate(JJ)}; ti=np.array([(pd.Timestamp(c)-days[0]).days for c in cal])
def sig(col,win,late=93,civ=7):
    o=np.zeros((len(days),len(JJ))); k=(pd.to_datetime(Db.day)-days[0]).dt.days.values+np.where(dodb,late,civ); q=Db.j.map(jj).values; g=(k<len(days))&~np.isnan(q.astype(float)); np.add.at(o,(k[g],q[g].astype(int)),Db[col].values[g]); a=np.cumsum(o,0); s=a-np.concatenate([np.zeros((win,len(JJ))),a[:-win]]); x=np.where((ti>=0)[:,None],s[np.maximum(ti,0)],np.nan)/dv; return big(np.where(has[:,JJ],x,np.nan))
print('ALONE'); X={}
for n,a in {'2 months':('c',63),'1 month':('c',31),'4 months':('c',126),'1 year':('c',364),'2 months, money paid at signing':('usd',63),'2 months, all 30 days later':('c',63,123,37),'2 months, if known next day (not possible)':('c',63,1,1)}.items(): X[n]=f(rr(sig(*a),G)); show('new contracts, '+n,path(X[n],T,scale=9.))
print('4TH TEAM'); 
for n in('2 months','4 months','1 year'):
    p=account(L+[X[n]]); show(n,p)
print(years(path(X['2 months'],T,scale=9.)))
