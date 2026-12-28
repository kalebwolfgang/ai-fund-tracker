import pyreadr,rdata,warnings; warnings.filterwarnings('ignore')
import numpy as np,pandas as pd
for f in('SP500_const','SP500'):
    d=rdata.read_rda(f'qrmdata/data/{f}.rda'); 
    for k,v in d.items(): print(f,k,type(v),getattr(v,'shape',None)); print(str(v)[:900])
