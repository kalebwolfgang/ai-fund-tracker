import itertools; exec(open('/home/claude/an/sf2.py').read().split("if __name__")[0])
p3,p6,p12=[rk(pastret[k]) for k in(3,6,12)]; rh=rk(a['holders']); nw=a['n_new']/a['holders'].clip(lower=5); rn=rk(nw); ro=rk(a['n_out']/a['holders'].clip(lower=5)); ru=rk(a['n_up']/a['holders'].clip(lower=5)); rd_=rk(a['n_down']/a['holders'].clip(lower=5)); rt=rk(tp); ri=rk(ihold); rg=rk(grow); sz=rk(pts)
high=A/A.rolling(12,min_periods=8).max()-1; mk=spy/spy.rolling(10,min_periods=6).mean()-1
c={'new owners top 10%':rn>.9,'new owners top 3%':rn>.97,'widely owned':rh>.6,'very widely owned':rh>.9,'few owners':rh<.4,'few selling out':ro<.3,'owners adding top 20%':ru>.8,'few owners trimming':rd_<.3,'topic funds buying':rt>.8,'topic funds selling':rt<.2,'index funds adding':ri>.8,'owner count jumping':rg>.9,'size added top 10%':sz>.9,'size cut bottom 10%':sz<.1,'12mo leader':p12>.8,'12mo top 5%':p12>.95,'12mo laggard':p12<.2,'6mo leader':p6>.8,'3mo dip':p3<.3,'3mo hot':p3>.8,'near 1yr high':high>-.05,'40%+ below high':high<-.4,'new owners rising 2 quarters':(nw>nw.shift(3))&(nw.shift(3)>nw.shift(6)),'market above 10mo avg':pd.DataFrame(np.repeat((mk>0).values[:,None],A.shape[1],1),A.index,A.columns),'market below 10mo avg':pd.DataFrame(np.repeat((mk<0).values[:,None],A.shape[1],1),A.index,A.columns)}
u=ok.values; CC=np.stack([(v.fillna(False).values&u) for v in c.values()]); n=list(c)
for H in(3,6,12):
    f=(A.ffill().shift(-H)/A.ffill()-1); f.iloc[-H:]=np.nan; f=f.clip(-.95,3).values; b=(spy.shift(-H)/spy-1).values[:,None]; win=(f>b); up=f>0; fin=np.isfinite(f)&np.isfinite(b)&u; tr=np.zeros_like(u); tr[:40]=1; tr=tr.astype(bool); bw=[win[fin&t].mean() for t in(tr,~tr)]; bu=[up[fin&t].mean() for t in(tr,~tr)]; o=[]
    for k in(2,3,4):
        for q in itertools.combinations(range(len(n)),k):
            z=fin.copy()
            for j in q: z&=CC[j]
            x,y=z&tr,z&~tr; nx,ny=x.sum(),y.sum()
            if nx<30 or ny<30: continue
            mx,my=len(np.unique(np.where(x)[0])),len(np.unique(np.where(y)[0])); 
            if mx<5 or my<5: continue
            o.append((q,nx,ny,win[x].mean(),win[y].mean(),up[x].mean(),up[y].mean()))
    o.sort(key=lambda t:-t[3]); top=o[:50]; both=sorted(o,key=lambda t:-min(t[3],t[4]))[:3]; print(f'FUND BUYING, hold {H}mo: stocks normally beat SPY {bw[0]*100:.0f}%/{bw[1]*100:.0f}%, up {bu[0]*100:.0f}%/{bu[1]*100:.0f}% | combos {len(o)} | 50 best early: {np.mean([t[3] for t in top])*100:.0f}% -> later {np.mean([t[4] for t in top])*100:.0f}%'); 
    for t in both: print('   ',' + '.join(n[j] for j in t[0]),'beat SPY %.0f%%/%.0f%% up %.0f%%/%.0f%% n %d/%d'%(t[3]*100,t[4]*100,t[5]*100,t[6]*100,t[1],t[2]))
