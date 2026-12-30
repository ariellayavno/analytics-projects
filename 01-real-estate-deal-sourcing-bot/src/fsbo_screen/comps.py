import pandas as pd, numpy as np, json, re
from dbfread import DBF
p=pd.read_pickle('parcels.pkl'); s=pd.read_pickle('sales.pkl')
ll=pd.DataFrame(iter(DBF('latlon.dbf',lowernames=True)))
p=p.merge(ll,on='folio',how='left')
s['s_date']=pd.to_datetime(s.s_date)
# sales slim
s=s[s.s_date>='2024-01-01'].copy()
s=s.merge(p[['folio','dor_c','site_addr','site_zip','tbeds','tbaths','act','eff','heat_ar','acreage','lat','lon','nbhc','sub','land','bldg','just','tstories','owner']].rename(columns={'nbhc':'pnbhc','sub':'psub'}),on='folio',how='left')
# prior sale for flip detection
s=s.sort_values(['folio','s_date'])
good=s[(s.vi=='I')&(s.s_amt>=20000)]
s['prev_date']=s.groupby('folio').s_date.shift(1); s['prev_amt']=s.groupby('folio').s_amt.shift(1)
s.to_pickle('s_slim.pkl'); p.to_pickle('p_ll.pkl')
print(len(s))
