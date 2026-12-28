src=open('/home/claude/an/sf3.py').read(); src=src[:src.index("print('=== WELL OWNED")]+src[src.index("ar=rd('areas')"):]; src=src[:src.index("print(pd.DataFrame([at(v,k)")]; exec(src)
newin=new.where(ok&(rk(a['holders'])>.6)).rank(axis=1,pct=True)
# cleaner area measure: same stocks both times (today's members), growth in how many active funds hold them
Hh=a['holders']; CL={}; 
for L in(6,9,12,15):
    d={}
    for ar_ in areas:
        z_=mem[(mem.area==ar_)&(mem.of>=2)]; w={q_:x.set_index('k').w for q_,x in z_.groupby('qt')}; o=[]
        for i,(m_,q_) in enumerate(zip(M,qt)):
            ww=w.get(prevq(q_)); 
            if ww is None or i<L+3: o.append(np.nan); continue
            ks=[k for k in ww.index if k in Hh.columns]; h1,h0=Hh.loc[m_,ks],Hh.iloc[i-L][ks]; g_=((h1-h0)/(h1+h0).clip(lower=10)*2).where((h1+h0)>=10); W=ww[ks].where(g_.notna()); o.append((g_*W).sum()/W.sum() if W.notna().sum()>=5 else np.nan)
        d[ar_]=o
    CL[L]=pd.DataFrame(d,index=M)
rp_=rep/rep.shift(12)
cols='x|1mo|t|3mo|t|6mo|t|to22|from23|vsSPY'.split('|'); rows=[]
for L in(6,9,12,15): rows.append(at(share/share.shift(L)-1,f'more funds own the area, {L}mo'))
for L in(6,9,12,15): rows.append(at(CL[L],f'same stocks, more funds own them, {L}mo'))
for K in(3,8): rows.append(at(cr12,f'12mo, top {K} areas',K)); rows.append(at(CL[12],f'same stocks 12mo, top {K} areas',K))
rows.append(at(-cr12,'fewest new owners, bottom 5')); rows.append(at(-CL[12],'same stocks: losing owners, bottom 5')); rows.append(at(z(CL[12])+z(pa[12]),'same stocks 12mo + price leader')); rows.append(at(z(CL[12])-z(pa[12]),'gaining owners but price lagging'))
print(pd.DataFrame(rows,columns=cols).to_string(index=False)); print('link with 12mo price gain',round(CL[12].corrwith(pa[12],axis=1,method='spearman').mean(),2),round(cr12.corrwith(pa[12],axis=1,method='spearman').mean(),2))
f3=np.exp(np.log1p(AR).rolling(3).sum().shift(-2))-1
R=cr12.where(f3.notna()).rank(axis=1,ascending=False); base=(f3.where(R<=5).mean(axis=1)-f3.mean(axis=1)).dropna().mean()*100/3; print('leave one area out (3mo hold, all %.2f):'%base,{c:round(float((f3.drop(columns=c).where(cr12.drop(columns=c).where(f3.notna()).rank(axis=1,ascending=False)<=5).mean(axis=1)-f3.drop(columns=c).mean(axis=1)).dropna().mean()*100/3),2) for c in cr12.columns if (R[c]<=5).sum()>8})
# LUCK: slide each score table in time and relabel areas; best |t| over every signal tried
rng=np.random.default_rng(2); f1=AR; sig=[v for v in T.values()]
def tt(s,f,K=5): s=s.where(f.notna()); q=s.rank(axis=1,ascending=False,method='first'); e=(f.where(q<=K).mean(axis=1)-f.mean(axis=1))[s.notna().sum(axis=1)>=8].dropna(); return e.mean()/e.std()*len(e)**.5 if len(e)>20 else 0
real=[tt(s,f1) for s in sig]; print('areas real best t',round(max(real),2),list(T)[int(np.argmax(real))]); B=[]
for _ in range(300):
    k=int(rng.integers(8,len(M)-8)); pm=rng.permutation(31); fz=pd.DataFrame(np.roll(f1.values,k,axis=0)[:,pm],f1.index,f1.columns); B.append(max(tt(s,fz) for s in sig))
print('chance the best of 17 area signals is this good by luck: %.0f%%'%((np.array(B)>=max(real)).mean()*100))
# stocks: joint monthly sign flips over the 23 signals
src=open('/home/claude/an/sf2.py').read(); i=src.index("    ra,rn") if "    ra,rn" in src else src.index("ra,rn,rnet"); j=src.index("    print(pd.DataFrame([show"); blk=src[i:j]; import textwrap; exec(blk.replace("\n     '","\n'").replace("\n    acc","\nacc").replace("\n    S=","\nS="))
E={k:port(v,1)[0] for k,v in S.items()}; E['new in, widely owned top 10%']=port(newin>.9,1)[0]; E=pd.DataFrame(E); tr=(E.mean()/E.std()*np.sqrt(E.notna().sum())); V=E.fillna(0).values; Lk=[]
for _ in range(4000): v=V*rng.choice([-1,1],len(V))[:,None]; Lk.append((v.mean(0)/v.std(0)*len(v)**.5).max())
print('stocks top t',tr.sort_values(ascending=False).head(4).round(2).to_dict(),'chance: %.0f%%'%((np.array(Lk)>=tr['new in, widely owned top 10%']).mean()*100))
# both together: new owners at the stock level inside areas gaining owners
# RKLB and space now, using filings through the newest month
allm=sorted(mv.mon.unique()); g2=lambda k,kind,c:mv[(mv.k==k)&(mv.kind==kind)].set_index('mon')[c].reindex(allm).fillna(0).rolling(3).sum()
for t_ in('RKLB','CRWD','ASTS','LUNR'):
    ks=[k for k in st.index[st.ticker==t_]]; k=max(ks,key=lambda k:mv[mv.k==k].holders.sum()); print(t_,k,st.name[k],pd.DataFrame({'holders':g2(k,'active','holders'),'new':g2(k,'active','n_new'),'out':g2(k,'active','n_out'),'up':g2(k,'active','n_up'),'down':g2(k,'active','n_down')}).iloc[2::3].tail(8).astype(int).T.to_string())
