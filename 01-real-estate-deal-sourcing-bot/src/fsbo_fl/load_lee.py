"""Load Lee County Property Appraiser parcel file from raw/lee/. External county downloads are required and are not included in this repository."""
import pandas as pd, numpy as np
p=pd.read_csv('raw/lee/LCPA2611.txt',sep='\t',dtype=str,encoding='latin-1',quoting=3)
n=lambda c:pd.to_numeric(p[c],errors='coerce')
num=p.SiteNumber.fillna('').str.strip(); st=p.SiteStreet.fillna('').str.strip()
out=pd.DataFrame(dict(county='Lee',pid=p.Strap,parcel_disp=p.Strap,site=(num+' '+st).str.strip(),zip=p.SiteZip.str[:5],use=p.DORcode,use_desc=p.LandUseDesc,
  yr=n('MinBuiltYear'),eff=n('MaxBuiltYear'),sqft=n('HeatedArea'),units=n('NumUnits'),beds=n('Bedrooms'),baths=n('Bathrooms'),
  owner=p.OwnerName.fillna('')+' '+p.OwnerOthers.fillna(''),mail1=p.OwnerAddr1,mailcity=p.OwnerCity,mailstate=p.OwnerState,nbhd=p.TaxingDist,
  just=n('Just'),hx=n('HstdAmount'),lat=n('Latitude'),lon=n('Longitude'),legal=p.ShortLegal,parcel_type=p.CondoType,cond='',unit=p.SiteUnit.fillna(''),
  pool=p.Pool,city=p.SiteCity))
out.to_pickle('norm/lee_p.pkl')
L=[]
for i in range(1,5):
    L.append(pd.DataFrame(dict(county='Lee',pid=p.Strap,date=pd.to_datetime(p[f'Sale{i}Date'],format='%Y%m%d',errors='coerce'),price=n(f'Sale{i}Amount'),
       qual=np.where(p[f'Sale{i}TC'].isin(['01','02','03']),'Q','U'),vi=p[f'Sale{i}VI'],deed=p[f'Sale{i}TOC'],grantor='',grantee='',multi=p[f'Sale{i}TC'])))
so=pd.concat(L).dropna(subset=['date'])
so.to_pickle('norm/lee_s.pkl')
r=so[so.date>='2025-12-01']
print(out.shape,so.shape,so.date.max(),r.multi.value_counts().head(8).to_dict(),out.use.value_counts().head(10).to_dict())
