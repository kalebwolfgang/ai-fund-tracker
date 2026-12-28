from moves3 import *; import random
F=final3(); random.seed(7); ids=random.sample(range(len(S)),150)
for i in ids:
    p=P.get(S[i]['id']) or {}; print(i,nm(S[i]),'|',F[i][1],'|',re.sub(r'\s+',' ',(p.get('d') or 'NONE'))[:190].replace('together with its subsidiaries, ','').replace('through its subsidiaries, ',''))
