"""Normalize Orange County subject and sales extracts. Expects raw/orange/ files produced from the county GIS workflow."""
import json,requests,pandas as pd,numpy as np
d=json.load(open('raw/orange/subjects.json'))
L=pd.read_pickle('listings.pkl')
from addr import norm, unit
pick={}
for k,fs in d.items():
    st=L.loc[int(k),'address'].split(',')[0]; u=unit(st); ls=set(norm(st))
    best=None
    for f in fs:
        fu=(f.get('UNIT_NUM') or '').strip()
        s=set(norm(f['SITUS']))
        sc=len(s&ls)/len(s|ls)+(1 if u and fu==u else 0)
        if best is None or sc>best[0]: best=(sc,f)
    if best and best[0]>=0.99: pick[int(k)]=best[1]
rows=[]
for i,f in pick.items():
    mail=(f.get('ADD1') or '')
    rows.append(dict(li=i,county='Orange',pid=f['PARCEL'],parcel_disp=f['PARCEL'],site=f['SITUS'],zip=f.get('SITUS_ZIP'),use=f['DOR_CODE'],use_desc=f.get('MKTIDX'),
      yr=f.get('AYB'),eff=f.get('EYB'),sqft=f.get('LIVING_AREA'),beds=f.get('BEDS'),baths=f.get('BATH'),owner=(f.get('NAME1') or '')+((' / '+f['NAME2']) if f.get('NAME2') else ''),
      mail1=mail,mailcity=f.get('CITY'),mailstate=f.get('STATE'),nbhd=f.get('NBHD_CODE'),just=f.get('TOTAL_MKT'),hx=f.get('EXEMPT_CODE'),x=f.get('X_COORD'),y=f.get('Y_COORD'),
      lat=f.get('LATITUDE'),lon=f.get('LONGITUDE'),legal='',parcel_type=f.get('TYPE_CODE'),cond='',unit=f.get('UNIT_NUM'),last_sale_date=f.get('SALE_DATE'),last_sale_amt=f.get('SALE_ADJ_VALUE'),last_q=f.get('QUAL_CODE')))
P=pd.DataFrame(rows); P.to_pickle('norm/orange_subj.pkl'); print(P[['li','pid','site','use','yr','sqft','hx','mail1']].to_string())
# subject sales history
B="https://vgispublic.ocpafl.org/server/rest/services/DYNAMIC/Dynamic_Layers/MapServer/14/query"
w="PARCEL IN ("+",".join(f"'{p}'" for p in P.pid)+")"
j=requests.get(B,params=dict(where=w,outFields='PARCEL,SALE_DATE,SALE_AMT,ADJ_SALE_AMT,DEED_CODE,VAC_IMPR_CODE,SALE_DESCRIPTION,GRANTOR,GRANTEE',returnGeometry='false',f='json'),timeout=60).json()
H=pd.DataFrame([f['attributes'] for f in j.get('features',[])]); H['date']=pd.to_datetime(H.SALE_DATE,unit='ms'); H.to_pickle('norm/orange_subj_sales.pkl')
print(len(H), H.date.min()); print(H.groupby('PARCEL').size().describe())
s=pd.DataFrame(json.load(open('raw/orange/sales.json')))
s['date']=pd.to_datetime(s.SALE_DATE,unit='ms'); s=s[s.date<=pd.Timestamp('2026-12-09')]
s.to_pickle('norm/orange_sales.pkl'); print(len(s), s.date.max())
