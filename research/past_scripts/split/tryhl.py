import sys,csv,glob,random,collections,os,shutil
sys.path.insert(0,'/home/claude/split')
from moves3 import *
from phr import R as PH
F=final3(); L='/home/claude/ai-fund-tracker/data/labels/'; N='/home/claude/split/labels'; os.makedirs(N,exist_ok=True)
old={r['trend']:r for r in csv.DictReader(open('/tmp/oldphr.csv'))}; new={t:(a,b) for t,a,b in PH}
order=[]; 
for i in range(len(S)):
    pass
names=sorted({x for x in F.values()},key=lambda x:(x[0]=='Other',x))
with open(N+'/trend_phrases.csv','w',newline='') as f:
    w=csv.writer(f,lineterminator='\n'); w.writerow(['trend','phrases','phrases_with_a_business_word'])
    for a,t in names:
        if t=='Other': continue
        w.writerow([t,*(new[t] if t in new else (old[t]['phrases'],old[t]['phrases_with_a_business_word']))])
shutil.copy(L+'company_words.csv',N)
id2={S[i]['id']:F[i] for i in F}
rows=list(csv.DictReader(open(L+'trend_stocks.csv')))
with open(N+'/trend_stocks.csv','w',newline='') as f:
    w=csv.DictWriter(f,rows[0].keys(),lineterminator='\n'); w.writeheader()
    for r in rows: r['area'],r['trend']=id2[r['id']]; w.writerow(r)
if __name__=='__main__':
    sys.path.insert(0,'/home/claude/ai-fund-tracker')
    from collector import headlines as H
    m=H.Matcher(N); H_=[r for p in sorted(glob.glob('/home/claude/ai-fund-tracker/data/headlines/stories/*/*.csv')) for r in csv.DictReader(open(p))]
    print(len(H_)); hit=collections.defaultdict(list); c=collections.Counter(); none=0
    for r in H_:
        a,b,n=m.headline(r['headline']); none+=not(a or b)
        for t in a: hit[t].append(r['headline'])
        for t in b-a: c[t]+=1
    print('no match now',none); random.seed(3)
    for a,t in names:
        if t=='Other': continue
        v=hit[t]; print(f"## {t} words {len(v)} company {c[t]}"+('' if t in new else ' (old words)'))
        if t in new: [print('   ',x[:120]) for x in random.sample(v,min(9,len(v)))]
