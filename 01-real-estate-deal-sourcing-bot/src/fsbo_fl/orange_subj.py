"""Query Orange County Property Appraiser public GIS layers for subject parcels. Requires network access and listings.pkl; county bulk files are not stored in this repository."""
import requests,json,pandas as pd,re
from addr import norm
B="https://vgispublic.ocpafl.org/server/rest/services/DYNAMIC/Dynamic_Layers/MapServer/10/query"
L=pd.read_pickle('listings.pkl'); L=L[L.county=='Orange']
out={}
for i,r in L.iterrows():
    st=r.address.split(',')[0].strip(); t=norm(st); num=t[0]
    name=[x for x in t[1:] if x not in ('N','S','E','W')][0]
    w=f"SITUS LIKE '{num} %{name}%'"
    j=requests.get(B,params=dict(where=w,outFields='*',returnGeometry='false',f='json'),timeout=60).json()
    fs=[f['attributes'] for f in j.get('features',[])]
    out[i]=fs; print(i,st,'|',[(f.get('PARCEL'),f.get('SITUS'),f.get('ZIP_CODE') if 'ZIP_CODE' in f else f.get('ZIP')) for f in fs][:4])
json.dump(out,open('raw/orange/subjects.json','w'))
