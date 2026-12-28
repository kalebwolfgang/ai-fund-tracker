import csv,json,re,sys,glob,os
sys.path.insert(0,'/home/claude/ai-fund-tracker')
from collections import defaultdict
SP={r['Symbol']:r['GICS Sector'] for r in csv.DictReader(open('/home/claude/datasets/s-and-p-500-companies/data/constituents.csv'))}
BIG={'GOOGL','GOOG','META','AMZN','TSLA'}
N=defaultdict(int)
for t,s in SP.items(): N['Big internet' if t in BIG else s]+=1
AB={'Utilities':'Util','Consumer Staples':'Stap','Materials':'Mat','Consumer Discretionary':'Disc','Energy':'Enrg','Industrials':'Ind','Financials':'Fin','Real Estate':'RE','Health Care':'Hlth','Communication Services':'Comm','Information Technology':'Tech','Big internet':'Big'}
def norm(t): return re.sub(r' (US|UQ|UN|UW)$','',(t or '').strip()).replace('/','.').replace(' ','.')
def show(f,lab,rows):
    st=[(norm(t),w) for t,w in rows if t]; c=defaultdict(int); wt=defaultdict(float)
    for t in {x[0] for x in st}:
        if t in SP: c['Big internet' if t in BIG else SP[t]]+=1
    top=sorted((w or 0 for _,w in st),reverse=True)
    print(f"{f:26}{str(lab)[:10]:11}{len(st):4} stocks  top10 {sum(top[:10]):5.1f}%  "+' '.join(f"{AB[s]}{c[s]}" for s in AB))
    return c
