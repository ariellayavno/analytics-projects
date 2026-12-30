"""Load Pasco County Property Appraiser bulk files from raw/pasco/. External county downloads are required and are not included in this repository."""
import pandas as pd, numpy as np
R='raw/pasco/'
b=pd.read_csv(R+'building.csv',dtype=str,encoding='latin-1')
for c in ['Bldg_EffYrBlt','Bldg_ActYrBlt','Bldg_Bathrooms','Bldg_Heated_Sqft']: b[c]=pd.to_numeric(b[c],errors='coerce')
b1=b[b.Bldg_Num=='1']
bg=b1.groupby('Parcel_Num').agg(yr=('Bldg_ActYrBlt','min'),eff=('Bldg_EffYrBlt','max'),baths=('Bldg_Bathrooms','max'),sqft=('Bldg_Heated_Sqft','sum'),
   bstyle=('Bldg_Style_Desc','first'),cond=('Bldg_Observerd_Condition','first'),buse=('Bldg_Use_Desc','first'))
p=pd.read_csv(R+'parcel.csv',dtype=str,encoding='latin-1')
o=pd.read_csv(R+'owners.csv',dtype=str,encoding='latin-1').drop_duplicates('Parcel_Num')
s=pd.read_csv(R+'site_addresses.csv',dtype=str,encoding='latin-1')
s['site']=(s.ADDRESS_NUMBER.fillna('')+' '+s.STREET_NAME.fillna('')+' '+s.STREET_SUFFIX.fillna('')).str.strip()
s['unit']=s.UNIT_IDENTIFIER.fillna('')
s=s.sort_values('unit').drop_duplicates('PARCEL')
m=p.merge(bg,left_on='Parcel_Num',right_index=True,how='left').merge(o,on='Parcel_Num',how='left').merge(s,left_on='Parcel_Num',right_on='PARCEL',how='left')
out=pd.DataFrame(dict(county='Pasco',pid=m.Parcel_Num,parcel_disp=m.Parcel_Num,site=m.site,zip=m.ZIP_CODE.str[:5],use=m.Prop_Use_Code,use_desc=m.Prop_Use_Desc,
 yr=m.yr,eff=m.eff,sqft=m.sqft,units=np.nan,beds=np.nan,baths=m.baths,owner=m.Owner_Mail_Name1.fillna('')+np.where(m.Owner_Mail_Name2.fillna('')!='',' / '+m.Owner_Mail_Name2.fillna(''),''),
 mail1=m.Owner_Mail_Addr1,mailcity=m.Owner_Mail_City,mailstate=m.Owner_Mail_State,nbhd=m.NBHD_Code,just=pd.to_numeric(m.Just_Value,errors='coerce'),hx=m.Hmstd,
 lat=np.nan,lon=np.nan,legal='',parcel_type=m.bstyle,cond=m.cond,unit=m.unit))
out.to_pickle('norm/pasco_p.pkl')
sa=pd.read_csv(R+'sales_all.csv',dtype=str,encoding='latin-1')
so=pd.DataFrame(dict(county='Pasco',pid=sa.Parcel_Num,date=pd.to_datetime(sa.Sale_Date,format='%m/%d/%Y',errors='coerce'),price=pd.to_numeric(sa.Sale_Price,errors='coerce'),
  qual=sa.Sale_Qualified,vi=sa.Sale_VacImp,deed=sa.Sale_Deed_Type,grantor='',grantee='',multi=sa.Sale_Qalified_Code))
so.to_pickle('norm/pasco_s.pkl')
print(out.shape,so.shape,so.date.max(),out.cond.value_counts().head(10).to_dict(),out.use_desc.value_counts().head(12).to_dict())
