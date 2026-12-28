from load import *
import warnings; warnings.filterwarnings('ignore')
gr=(1+ret.fillna(0)).cumprod().where(C.notna()); old=[f for f in funds if C[f].first_valid_index()<='2024-12-31']
def run(select,uni,H=21,start=63):
    z=[]
    for off in(0,5,10,15):
        cur=None;nxt=None;o={}
        for i in range(start+off,len(C)-1):
            if (i-start-off)%H==0: nxt=select(i,uni);at=i+1
            if nxt is not None and i>=at: cur,nxt=nxt,None
            if cur is not None: o[C.index[i+1]]=ret.iloc[i+1][cur].mean() if len(cur) else 0
        z.append(pd.Series(o))
    return z
def show(n,z):
    T=lambda s:((1+s).prod()-1)*100; dd=np.mean([(((1+s).cumprod())/((1+s).cumprod()).cummax()-1).min()*100 for s in z])
    b=[]; 
    for s in z:
        m=np.arange(len(s))//21; f=lambda x:(1+x.reset_index(drop=True)).groupby(m).prod()-1; k=f(s); b.append([(k>f(ret[x].reindex(s.index))).mean() for x in('SPY','QQQ')]+[((k>f(ret.SPY.reindex(s.index)))&(k>f(ret.QQQ.reindex(s.index)))).mean()])
    b=np.mean(b,axis=0)*100
    print('%-44s total %4.0f%% (SPY %.0f QQQ %.0f) worst drop %.0f | months beating SPY %.0f QQQ %.0f both %.0f'%(n,np.mean([T(s) for s in z]),np.mean([T(ret.SPY.reindex(s.index)) for s in z]),np.mean([T(ret.QQQ.reindex(s.index)) for s in z]),dd,*b))
past=lambda i,u,L=63:(gr[u].iloc[i]/gr[u].iloc[i-L]-1).dropna()
def top(i,u): return list(past(i,u).nlargest(10).index)
def notbottom(i,u): s=past(i,u); return list(s[s>s.quantile(1/3)].index)
def bottom(i,u): s=past(i,u); return list(s[s<=s.quantile(1/3)].index)
th=fr.theme
def themes(k,minco=3):
    def f(i,u):
        s=past(i,u); g=s.groupby(th.reindex(s.index)).agg(['median','count']); g=g[g['count']>=minco]; t=g['median'].nlargest(k).index; return [x for x in s.index if th[x] in t]
    return f
def agree(i,u):   # themes where funds from 3+ different companies are in the top 20
    s=past(i,u).nlargest(20).index; c=pd.Series({x:fr.company[x] for x in s}).groupby(th.reindex(s)).nunique(); t=c[c>=3].index
    return [x for x in s if th[x] in t] or list(s)
def topabs(i,u): return [x for x in top(i,u) if past(i,u)[x]>0]
def trendoff(i,u): return top(i,u) if gr.QQQ.iloc[i]>gr.QQQ.iloc[max(0,i-100):i+1].mean() else ['SPY']
show('Top 10 funds by 3-month strength',run(top,old)); show('Everything but the weakest third',run(notbottom,old)); show('Weakest third only',run(bottom,old)); show('Every fund',run(lambda i,u:u,old))
show('Best 1 category',run(themes(1),old)); show('Best 2 categories',run(themes(2),old)); show('Best 3 categories',run(themes(3),old)); show('Categories with 3+ companies in the top 20',run(agree,old)); show('Top 10 but SPY when QQQ is weak',run(trendoff,old))
allu=[f for f in funds]; show('Agreement rule, new funds allowed',run(agree,allu)); show('Best 2 categories, new funds allowed',run(themes(2),allu))
for i in(-1,): 
    s=past(len(C)-1,allu); print('now agree:',agree(len(C)-1,allu)); g=s.groupby(th.reindex(s.index)).agg(['median','count']).sort_values('median'); print((g*[100,1]).round(0))
    s1=past(len(C)-1,allu,21); print('1-month theme',(s1.groupby(th.reindex(s1.index)).median().sort_values()*100).round(1).to_dict(),'SPY',round((gr.SPY.iloc[-1]/gr.SPY.iloc[-22]-1)*100,1),'QQQ',round((gr.QQQ.iloc[-1]/gr.QQQ.iloc[-22]-1)*100,1))
# history of leader category
for i in range(63,len(C),42):
    s=past(i,allu); g=s.groupby(th.reindex(s.index)).agg(['median','count']); g=g[g['count']>=3]; print(C.index[i],g['median'].nlargest(2).round(2).to_dict())
