import rdata,warnings,numpy as np,pandas as pd,pickle; warnings.filterwarnings('ignore')
D='/home/claude/a91quaini/sparseportfolioselection/data-raw/managed_portfolios_daily/'
L=open(D+'49_Industry_Portfolios_Daily.csv',errors='ignore').read().splitlines(); print(len(L)); print(*[l[:160] for l in L[:4]],sep='\n'); print([ (i,l[:80]) for i,l in enumerate(L) if 'verage' in l][:4])
print(*[l[:120] for l in L[-2:]],sep='\n')
print(open(D+'F-F_Research_Data_5_Factors_2x3_daily.csv').read()[:300])
