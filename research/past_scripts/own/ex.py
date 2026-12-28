import sys; sys.path.insert(0,'/home/claude/own'); from now import *
nm=[x['topic'] for x in tt]; n=ready+1; total=lead; line=np.exp(total); m=len(tt)
m100,m200,m50=T._mean(line,100),T._mean(line,200),T._mean(line,50); q=total-T._back(total,63); h=total-T._back(total,126); d=np.diff(total,axis=0,prepend=0); swing=h/(T._spread(d,126,100)*126**.5); rank=(h[:,None,:]>h[:,:,None]).sum(2)+1
slow=T._ema(line,60)-T._ema(line,130)
ins=[('above 100d',line>m100),('above 200d',line>m200),('3mo +5',q>.05),('3mo +10',q>.10),('6mo +10',h>.10),('swing1',swing>1),('swing1.5',swing>1.5),('top fifth 6mo',rank<=round(m/5))]; outs=[('macd<0',slow<0),('below200',line<m200),('below100',line<m100)]
for t in('Defense electronics','Big defense','Firewalls'):
    j=nm.index(t); print('\n',t,'score',round(s2[n-1,j]*100,1),'q',q[-1,j],'h',h[-1,j],'rank',rank[-1,j],'fits',f2[n-1,j]); tot=[]
    for a,x in ins:
        r=[]
        for b_,o in outs:
            on=False
            for k in range(T.WARM,n): on=(on or x[k,j]) and not o[k,j]
            r.append(on)
        on=False;best=0
        for k in range(T.WARM,n):
            best=max(best,line[k,j]) if on else 0; st_=on and line[k,j]>=best*.85; new=x[k,j] and not on; best=line[k,j] if new else best; on=bool(st_ or new)
        r.append(on); tot+=r; print(f'  {a:14s} now {bool(x[-1,j])}  yes with outs macd/200/100/15%:',[int(v) for v in r])
    print('  outs true now',[(b_,bool(o[-1,j])) for b_,o in outs],'yes votes today',sum(tot),'of 32 =',round(sum(tot)/32*100))
