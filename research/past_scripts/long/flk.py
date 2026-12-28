src=open('/home/claude/an/bt.py').read().split("S={}")[0]; exec(src); os.chdir('/home/claude/long'); sys.path.insert(0,'/home/claude/long')
import fl
# total-return price with real price level kept for the minimum-price filter
X=T.copy(); X=X.where(C>3)*100; D=fl.flocks(X,'KB',vol=DV.rolling(20,min_periods=10).median().fillna(0),need=200)
print(D[D.date==D.date.max()].sort_values('a63',ascending=False)[['mem','a63','coh_new','br63','jolt','steady']].head(12).round(2).to_string())
pickle.dump((T,pd.Series(TH)),open('KB_T.pkl','wb'))
