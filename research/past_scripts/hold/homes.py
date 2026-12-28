import json,csv,re
P=json.load(open('/home/claude/hold/profiles.json'))
page=json.load(open('docs/data/trend_list.json')); S={s['id']:s for s in json.load(open('docs/data/stocks.json'))}
M={'Banks - Regional':'Regional banks','Banks - Diversified':'Big banks','Biotechnology':None,'Oil & Gas E&P':'Oil producers and refiners','Oil & Gas Integrated':'Oil producers and refiners','Oil & Gas Refining & Marketing':'Oil producers and refiners','Specialty Retail':'Stores','Residential Construction':'Homebuilders and building supplies','Asset Management':'Investment firms','Apparel Retail':'Clothes and shoes','Trucking':'Railroads, trucking and shipping','Airlines':'Airlines, hotels, travel and casinos','Internet Retail':'Online shopping','Gold':'Gold, silver and platinum','Auto & Truck Dealerships':'Stores','Specialty Chemicals':'Chemicals and packaging','Chemicals':'Chemicals and packaging','Building Products & Equipment':'Homebuilders and building supplies','Packaged Foods':'Food, drinks and tobacco','Medical Instruments & Supplies':'Medical devices','Medical Devices':'Medical devices','Discount Stores':'Stores','Department Stores':'Stores','Grocery Stores':'Stores','Integrated Freight & Logistics':'Railroads, trucking and shipping','Packaging & Containers':'Chemicals and packaging','Marine Shipping':'Railroads, trucking and shipping','Medical Care Facilities':'Hospitals and health insurers','Healthcare Plans':'Hospitals and health insurers','Copper':'Steel, copper, aluminum and coal','Household & Personal Products':'Household, beauty and toy brands','Beverages - Wineries & Distilleries':'Food, drinks and tobacco','Beverages - Brewers':'Food, drinks and tobacco','Tobacco':'Food, drinks and tobacco','Food Distribution':'Food, drinks and tobacco','Lumber & Wood Production':'Homebuilders and building supplies','Utilities - Regulated Water':'Clean water','Apparel Manufacturing':'Clothes and shoes'}
X={'AXP': 'Card payments', 'SYF': 'Card payments', 'GLEN': 'Steel, copper, aluminum and coal', '105560': 'Big banks', 'KB': 'Big banks', 'BATS': 'Food, drinks and tobacco', 'IMB': 'Food, drinks and tobacco', 'TRP': 'Natural gas', 'BKV': 'Natural gas', 'GMEXICO B': 'Steel, copper, aluminum and coal', 'ADP': 'Business apps', 'SM': 'Oil producers and refiners', 'FIS': 'Card payments', 'JKHY': 'Industry software', 'HSIC': 'Hospitals and health insurers', 'NCLH': 'Airlines, hotels, travel and casinos', 'AER': 'Airlines, hotels, travel and casinos', 'RSG': 'Business services', 'CCS': 'Homebuilders and building supplies', 'NUAI': 'AI cloud renters', 'HTH': 'Regional banks', 'REAL': 'Online shopping', 'DBS SP': 'Big banks', 'UPBD': 'Online lending', 'CSH-U.CN': 'Real estate', 'SNDA': 'Real estate', 'SIG': 'Stores', 'LAND.LN': 'Real estate', '002714': 'Food, drinks and tobacco', 'CAREIT.SP': 'Real estate', 'PMZ-U.CN': 'Real estate', 'UPM': 'Chemicals and packaging', 'UTDPLT': 'Food, drinks and tobacco', 'BBOX.LN': 'Real estate', 'LI.FP': 'Real estate', '601899': 'Steel, copper, aluminum and coal', 'SGP.AU': 'Real estate', 'SKE': 'Gold, silver and platinum', 'PETR4': 'Oil producers and refiners', 'KEL': 'Oil producers and refiners', 'FM': 'Steel, copper, aluminum and coal', 'GMIN': 'Gold, silver and platinum', 'UHAL.B': 'Railroads, trucking and shipping', '8802.JP': 'Real estate', 'STO': 'Natural gas', 'ARTG': 'Gold, silver and platinum', 'K': 'Gold, silver and platinum', 'REI-U.CN': 'Real estate', 'EMR': 'Gold, silver and platinum', '2020': 'Chemicals and packaging', 'STERV': 'Chemicals and packaging', 'ANTO': 'Steel, copper, aluminum and coal', 'VALE': 'Steel, copper, aluminum and coal', 'CMM': 'Gold, silver and platinum', 'IFP': 'Homebuilders and building supplies', 'NGEX': 'Steel, copper, aluminum and coal', 'ANG': 'Gold, silver and platinum', 'BP.': 'Oil producers and refiners', 'KLBN11': 'Chemicals and packaging', 'DPM': 'Gold, silver and platinum', 'HMMC': 'Gold, silver and platinum', 'IAU': 'Gold, silver and platinum', 'FIP': 'Railroads, trucking and shipping', 'USAS': 'Gold, silver and platinum', 'IE': 'Steel, copper, aluminum and coal', 'SCCO': 'Steel, copper, aluminum and coal', 'SRT': 'Lab tools', 'MLTX': 'Immune system drugs', 'OKUR': 'Cancer drugs', 'CABA': 'Immune system drugs', 'ABVX': 'Immune system drugs', 'BRVE': 'Heart, kidney and liver drugs', 'BCAX': 'Cancer drugs', 'SLDB': 'Gene editing', 'ETRA': 'Immune system drugs', 'VOR': 'Immune system drugs', 'CBIO': 'Cancer drugs', 'TECX': 'Heart, kidney and liver drugs', 'MPLT': 'Brain drugs', 'MAZE': 'Heart, kidney and liver drugs', 'AVZO': 'Cancer drugs', 'BDTX': 'Cancer drugs', 'RCUS': 'Cancer drugs', 'KLRA': 'Weight loss drugs', 'AVTX': 'Immune system drugs', 'SDGR': 'AI drug discovery', 'ANNX': 'Immune system drugs', '': 'Other', 'RF': 'Regional banks', 'DNB NO': 'Big banks', 'DANSKE DC': 'Big banks', 'UBS': 'Investment firms', 'BNY': 'Investment firms', 'TFC': 'Big banks', 'LULU': 'Clothes and shoes', 'ELF': 'Household, beauty and toy brands', 'PRX NA': 'China internet', 'EXO NA': 'Investment firms', 'NEWT': 'Regional banks', 'BKE': 'Clothes and shoes'}
I={"BBG001S5Z1X8":"Steel, copper, aluminum and coal"}
def home(i):
    s=S[i]; t=(s['ticker'] or '').replace(' US','')
    if i in I: return I[i],'by hand'
    if t in X: return X[t],'by hand'
    p=P.get(t) or {}
    k=p.get('industry') or ''
    if k.startswith('REIT'): return 'Real estate',k
    if k.startswith('Insurance'): return 'Insurance',k
    return M.get(k),k
if __name__=='__main__':
    T={r['trend'] for r in csv.DictReader(open('data/labels/trends.csv'))}
    out=[];miss=[]
    for w in page['waiting']:
        h,k=home(w['id'])
        if h not in T: miss.append((w['id'],w['ticker'],w['name'],h,k)); continue
        t=(w['ticker'] or '').replace(' US',''); p=P.get(t) or {}
        ok=p.get('text') and w['id'] not in I and t not in('ANG','IAU')
        out.append({'id':w['id'],'ticker':w['ticker'],'name':w['name'],'trend':h,'also':'','date':'2026-12-26','checked':'company description Dec 26, 2026' if ok else 'not checked: no current description found'})
    print(len(out),'miss',miss)
    from collections import Counter,defaultdict
    d=defaultdict(list)
    for o in out: d[o['trend']].append(o['ticker'])
    for a,b in sorted(d.items(),key=lambda x:-len(x[1])): print(a,len(b),b[:14])
    if not miss:
        f='data/labels/trend_homes.csv'; raw=open(f,newline='').read(); nl='\r\n' if '\r\n' in raw else '\n'
        have={r['id'] for r in csv.DictReader(open(f))}
        with open(f,'a',newline='') as g:
            if not raw.endswith(nl): g.write(nl)
            wr=csv.DictWriter(g,['id','ticker','name','trend','also','date','checked'],lineterminator=nl); wr.writerows(o for o in out if o['id'] not in have)
