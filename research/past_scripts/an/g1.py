import pandas as pd,numpy as np,glob,os,sys
from load import *
fs=[d for d in glob.glob(R+'data/market/*/') if 'etf' not in d]; print(fs)
for d in fs:
    f=sorted(glob.glob(d+'*.csv')); print(d,len(f),f[-1:]); 
    if f: x=pd.read_csv(f[-1]); print(x.shape,list(x.columns)); print(x.head(2).to_string())
