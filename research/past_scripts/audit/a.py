from base import *
c=collections.Counter(s['trend'] for s in S)
print(len(S),len(set(s['id'] for s in S)))
for t in T: print(f"{t['area']} > {t['trend']} [{c[t['trend']]}]: {t['description']}")
print(collections.Counter(H[s['id']]['checked'][:22] for s in S))
print('no desc',sum(s['id'] not in P for s in S))
import statistics
print('len',sum(len(P[s['id']].get('d')or'') for s in S if s['id'] in P)/2900)
print(sum(not P[s['id']].get('d') for s in S if s['id'] in P),'empty d')
print(collections.Counter(tuple(sorted(P[k])) for k in P))
