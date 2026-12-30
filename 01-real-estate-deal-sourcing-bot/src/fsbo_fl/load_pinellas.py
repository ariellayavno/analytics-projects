"""Load Pinellas County Property Appraiser bulk files from raw/pinellas/. External county downloads are required and are not included in this repository."""
import pandas as pd, numpy as np
R='raw/pinellas/'
p=pd.read_csv(R+'RP_PROPERTY_INFO.csv',dtype=str,encoding='latin-1',low_memory=False)
cols=p.columns.tolist()

p=p.rename(columns={'YEAR_BUILT.1':'YEAR_BUILT2'})
out=pd.DataFrame(dict(county='Pinellas',pid=p.STRAP,parcel_disp=p.PARCEL_NUMBER,site=p.SITE_ADDRESS,zip=p.STR_ZIP.str[:5],
  use=p.PROPERTY_USE.str[:4],use_desc=p.PROPERTY_USE,yr=pd.to_numeric(p.YEAR_BUILT,errors='coerce'),eff=pd.to_numeric(p.YEAR_BUILT2,errors='coerce'),
  sqft=pd.to_numeric(p.TOTAL_LIVING_SQFT,errors='coerce'),units=pd.to_numeric(p.TOTAL_LIVING_UNITS,errors='coerce'),beds=np.nan,baths=np.nan,
  owner=p.OWNER1.fillna('')+np.where(p.OWNER2.fillna('')!='',' / '+p.OWNER2.fillna(''),''),mail1=p.MAILING_ADDRESS_1,mailcity=p.MAILING_CITY,mailstate=p.MAILING_STATE,
  nbhd=p.NBORHOOD_CD,just=pd.to_numeric(p.CNTY_JST_VALUE,errors='coerce'),hx=p.HX_CAP,lat=pd.to_numeric(p.LATITUDE,errors='coerce'),lon=pd.to_numeric(p.LONGITUDE,errors='coerce'),
  legal=p.LEGAL,parcel_type=p.PARCEL_TYPE))
out.to_pickle('norm/pinellas_p.pkl')
s=pd.read_csv(R+'RP_SALES.csv',dtype=str,encoding='latin-1')
so=pd.DataFrame(dict(county='Pinellas',pid=s.STRAP,date=pd.to_datetime(s.SALE_DATE,errors='coerce'),price=pd.to_numeric(s.PRICE,errors='coerce'),
   qual=s.QUALIFIED_FLG,vi=s.VACANT_IMPROVED,deed='',grantor=s.GRANTOR,grantee=s.GRANTEE,multi=s.MULTI_SALES_YN))
so.to_pickle('norm/pinellas_s.pkl')
print(out.shape, so.shape, so.date.min(), so.date.max(), so.qual.value_counts().to_dict(), out.use_desc.value_counts().head(15))
print(out.hx.value_counts().head())
