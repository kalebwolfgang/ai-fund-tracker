import re
s=open('/home/claude/an/sf4.py').read(); s=s[:s.index("cols='x|1mo")]; exec(s)
last=M[-1]; print('last month',last)
t=pd.DataFrame({'owners_share_chg_12mo%':cr12.loc[last]*100,'rank12':cr12.loc[last].rank(ascending=False),'3mo%':cr.loc[last]*100,'same_stocks_12mo%':CL[12].loc[last]*100,'rank_same':CL[12].loc[last].rank(ascending=False),'same6':CL[6].loc[last]*100,'net3mo':net_.loc[last]*100,'px12':pa[12].loc[last]*100}).sort_values('rank12'); print(t.round(1).to_string()); print('ago 12mo cyber rank',cr12.filter(like='yber').iloc[-14:].round(3).T.to_string())
