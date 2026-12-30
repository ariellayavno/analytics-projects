"""Load Marion County Property Appraiser data and sales files from raw/marion/. External county downloads are required and are not included in this repository."""
import pandas as pd, numpy as np, glob
p=pd.read_csv(glob.glob('raw/marion/MCPA226DataWeb_*.csv')[0],dtype=str,encoding='latin-1')
n=lambda c:pd.to_numeric(p[c],errors='coerce')
out=pd.DataFrame(dict(county='Marion',pid=p.PARCEL,parcel_disp=p.PARCEL,site=p.SITUS_1.fillna('').str.strip(),zip=p.SITUS_ZIP.str[:5],use=p.PC,use_desc=p.PC,
  yr=n('YRBLT1'),eff=np.nan,sqft=n('RESUSESF'),units=n('NBRUNITS'),beds=n('BEDS'),baths=n('BATHS'),owner=p['OWNER 1'].fillna('')+np.where(p['OWNER 2'].fillna('')!='',' / '+p['OWNER 2'].fillna(''),''),
  mail1=p['MAILING ADDRESS1'],mailcity=p['MAILING CITY'],mailstate=p['MAILING STATE'],nbhd=p.NABRHD,just=n('2026_CERTIFIED_TOT_VAL'),hx=p.HX,lat=np.nan,lon=np.nan,legal='',
  parcel_type=p.TYPE1,cond=p.COND,unit=p.SITUS_2.fillna(''),city=p.SITUS_CITY,mkt=p.MRKT_AREA))
out.to_pickle('norm/marion_p.pkl')
L=[]
for y in ['25','26']:
    m=pd.read_csv(f'raw/marion/{y}MCPA_Sales_csv.csv',skiprows=2,dtype=str)
    L.append(pd.DataFrame(dict(county='Marion',pid=m.PIN.str.strip(),date=pd.to_datetime(m.Date.str.strip()+'/15',format='%Y/%m/%d',errors='coerce'),price=pd.to_numeric(m.Price,errors='coerce'),
      qual=m.QU.str.strip(),vi=m.VI.str.strip(),deed=m.IN,grantor='',grantee=m.Name,multi=m.PC)))
# last sale from roll
L.append(pd.DataFrame(dict(county='Marion',pid=p.PARCEL,date=pd.to_datetime(p.YR1.fillna('')+'-'+p.MO1.fillna('').str.zfill(2)+'-15',errors='coerce'),price=n('PR_1'),qual=p.Q1,vi=p.VI1,deed=p.INST1,grantor='',grantee='',multi='roll')))
so=pd.concat(L).dropna(subset=['date']).drop_duplicates(['pid','date','price'])
so.to_pickle('norm/marion_s.pkl')
print(out.shape,so.shape,so.date.max(),out.use.value_counts().head(10).to_dict(),out.cond.value_counts().head(8).to_dict())
