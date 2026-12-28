exec(open('a6.py').read().split("if __name__=='__main__'")[0]); from a1 import feats
E=pickle.load(open('E.pkl','rb')); CAT,CR,F,th_=pickle.load(open('CAT.pkl','rb')); ix=[int(str(d)[:10].replace('-','')) for d in CAT.index]
X=CAT.pct_change(fill_method=None).fillna(0); X.index=ix; m=E.SPY.pct_change().fillna(0); m.index=ix
M=(1+m).cumprod(); s200=M.rolling(200,min_periods=60).mean(); sl=M<s200; print('SPY below its long average (60d+ warmup):',[ (a,b) for a,b in zip(sl.index[sl&~sl.shift(1,fill_value=False)],sl.index[sl&~sl.shift(-1,fill_value=False)])]); off=M/M.cummax()-1; print('worst dips',{q:round(off[(off.index//100)==q].min()*100,1) for q in sorted(set(off.index//100))})
c,nt,x,R,P,z=feats(X,m); m63=lambda b:b.rolling(63,min_periods=1).max()>0; bc=lambda b:pd.DataFrame(np.repeat(np.asarray(b)[:,None],X.shape[1],1),X.index,X.columns)
c['slump now or in past 3mo']=bc(m63(sl)); c['market <200d']=bc(sl); c['no slump for 3mo']=bc(~m63(sl)); c['market 5%+ off its high']=bc(m63(off<-.05)); 
FA={'any leader':[],'leader + slump now/past 3mo':['slump now or in past 3mo'],'leader + 5% dip now/past 3mo':['market 5%+ off its high'],'leader, no slump lately':['no slump for 3mo'],'quiet leader':['no jolt'],'leader WITH jolt':['jolt: a 3.5x up day in 3mo'],'quiet + slump/after':['no jolt','slump now or in past 3mo'],'gain survives losing best day':['gain survives losing best day'],'survives + slump/after':['gain survives losing best day','slump now or in past 3mo'],'bouncy + slump/after':['bouncy (risk above market)','slump now or in past 3mo']}
LEAD=[k for k in LEAD if '12mo' not in k]; EX=[e for e in EX if '12mo' not in e]+['line<100d']
fw=lambda v:float((np.prod(1+v)-1)*100)
for st_ in(20250701,20260101):
  print('\n16 CATEGORIES from',st_)
  for cap in(3,5):
    for k,n in FA.items():
        tot=[];b=[];each=[];held=[]
        for o in range(5):
            B=Bed(X,m,c,x,R,z,[(st_,20991231)],start=126,off=o); rr=famrules(B,n,cap); out,p=B.run(rr,path=True); g=B.d>=st_; tot.append(fw(p.mean(0)[g]+B.mk[g])); b.append(fw(B.mk[g])); each+=[fw(q[g]+B.mk[g]) for q in p]; held.append(out[:,0,3].mean())
        print(f'  max {cap} {k:34s} total {np.mean(tot):5.0f}% SPY {np.mean(b):.0f}% | versions beating SPY {np.mean(np.array(each)>np.mean(b))*100:.0f}% range {np.percentile(each,10):.0f}..{np.percentile(each,90):.0f} held {np.mean(held):.1f}')
# same ingredient lift on the long beds, simple numbers
