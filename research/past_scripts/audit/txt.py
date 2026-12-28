from base import *; import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import cross_val_predict
import warnings; warnings.filterwarnings('ignore')
X=[s for s in S if s['id'] in P and P[s['id']].get('d')]
geo=r'\b(China|Japan|Korea|Taiwan|United States|Europe|Asia|Pacific|America|Canada|India|founded|headquartered|incorporated|based in|formerly|was|name|changed|its|subsidiary|People|Republic)\b'
tx=[re.sub(geo,' ',(P[s['id']]['d'])+' '+' '.join([P[s['id']].get('i') or '']*3)) for s in X]
v=TfidfVectorizer(ngram_range=(1,2),min_df=2,max_df=.3,sublinear_tf=True,stop_words='english'); M=v.fit_transform(tx)
y=np.array([s['trend'] for s in X])
# kNN leave one out
K=(M@M.T).toarray(); np.fill_diagonal(K,0)
# drop near-identical (same company twice)
K[K>.97]=0
cl=sorted(set(y)); ci={c:i for i,c in enumerate(cl)}; sc=np.zeros((len(X),len(cl)))
for i in range(len(X)):
    nn=np.argsort(-K[i])[:12]
    for j in nn: sc[i,ci[y[j]]]+=K[i,j]
sc/=sc.sum(1,keepdims=True)+1e-9
from sklearn.svm import LinearSVC
from sklearn.model_selection import KFold
dec=cross_val_predict(LinearSVC(C=.6,class_weight='balanced'),M,y,cv=KFold(12,shuffle=True,random_state=1),method='predict')
out={}
for i,s in enumerate(X):
    o=np.argsort(-sc[i]); out[s['id']]=dict(knn=cl[o[0]],kp=float(sc[i,o[0]]),own=float(sc[i,ci[y[i]]]),svm=dec[i],near=[X[j]['ticker'] or X[j]['name'][:15] for j in np.argsort(-K[i])[:4]])
json.dump(out,open('txt.json','w'))
print('knn right',np.mean([out[s['id']]['knn']==s['trend'] for s in X]),'svm right',np.mean(dec==y))
f=[s for s in X if out[s['id']]['knn']!=s['trend'] and out[s['id']]['svm']!=s['trend']]
g=[s for s in f if out[s['id']]['knn']==out[s['id']]['svm']]
print('both disagree',len(f),'both agree on another',len(g))
