"""Load Polk County Property Appraiser FTP CAMA files from raw/polk/FTP_CAMA/. External county downloads are required and are not included in this repository."""
import pandas as pd, numpy as np
R='raw/polk/FTP_CAMA/'
rd=lambda f,**k: pd.read_csv(R+f,dtype=str,encoding='latin-1',**k)
b=rd('ftp_bldg.txt',usecols=['PARCEL_ID','BLD_NUM','IMPR_TYPE','IMPR_TYPE_DESC','BATH','BEDROOM','EFF_YEAR','YEARBUILT','LIVINGAREA','UNITS'])
for c in ['BATH','BEDROOM','EFF_YEAR','YEARBUILT','LIVINGAREA','UNITS']: b[c]=pd.to_numeric(b[c],errors='coerce')
bg=b.sort_values('BLD_NUM').groupby('PARCEL_ID').agg(yr=('YEARBUILT','first'),eff=('EFF_YEAR','first'),baths=('BATH','first'),beds=('BEDROOM','first'),
   sqft=('LIVINGAREA','first'),units=('UNITS','first'),btype=('IMPR_TYPE_DESC','first'),nb=('BLD_NUM','count'))
p=rd('ftp_parcel.txt',usecols=['PARCEL_ID','DORUS_CODE','DORDESC1','NH_CD','HOMESTEAD','TOTALVAL'])
o=rd('ftp_owner.txt').sort_values('LN_NUM')
og=o.groupby('PARCEL_ID').agg(owner=('NAME',lambda x:' / '.join(x.dropna()[:2])),mail1=('ADDR_1','first'),mailcity=('CITY','first'),mailstate=('STATE','first'))
s=rd('ftp_site.txt').sort_values(['LN_NUM','BLD_NUM']).drop_duplicates('PARCEL_ID')
f=lambda c:s[c].fillna('').str.strip()
s['site']=(f('STR_NUM')+' '+f('STR_PFX')+' '+f('STR')+' '+f('STR_SFX')+' '+f('STR_SFX_DIR')).str.replace(r'\s+',' ',regex=True).str.strip()
m=p.merge(bg,left_on='PARCEL_ID',right_index=True,how='left').merge(og,left_on='PARCEL_ID',right_index=True,how='left').merge(s[['PARCEL_ID','site','ZIP','STR_UNIT']],on='PARCEL_ID',how='left')
out=pd.DataFrame(dict(county='Polk',pid=m.PARCEL_ID,parcel_disp=m.PARCEL_ID,site=m.site,zip=m.ZIP.str[:5],use=m.DORUS_CODE,use_desc=m.DORDESC1,yr=m.yr,eff=m.eff,sqft=m.sqft,units=m.units,
  beds=m.beds,baths=m.baths,owner=m.owner,mail1=m.mail1,mailcity=m.mailcity,mailstate=m.mailstate,nbhd=m.NH_CD,just=pd.to_numeric(m.TOTALVAL,errors='coerce'),
  hx=m.HOMESTEAD,lat=np.nan,lon=np.nan,legal='',parcel_type=m.btype,cond='',unit=m.STR_UNIT.fillna('').str.strip()))
out.to_pickle('norm/polk_p.pkl')
sa=rd('ftp_sales.txt',usecols=['PARCEL_ID','SALEDT','PRICE','SALETYPE','INSTRTYP','GRANTOR','GRANTEE','TRNS_CD'])
so=pd.DataFrame(dict(county='Polk',pid=sa.PARCEL_ID,date=pd.to_datetime(sa.SALEDT,format='%m/%d/%Y',errors='coerce'),price=pd.to_numeric(sa.PRICE,errors='coerce'),
  qual=np.where(sa.INSTRTYP.isin(['01','02','03']),'Q','U'),vi=sa.SALETYPE,deed=sa.TRNS_CD,grantor=sa.GRANTOR,grantee=sa.GRANTEE,multi=sa.INSTRTYP))
so.to_pickle('norm/polk_s.pkl')
print(out.shape,so.shape,so.date.max(),out.use_desc.value_counts().head(12).to_dict(), out.hx.value_counts().head(5).to_dict())
