"""Build all-address tables for Pasco and Polk from county bulk files under raw/. Those downloads are excluded from this repository."""
import pandas as pd
# all-address tables for Pasco and Polk (parks can have many addresses per parcel)
s=pd.read_csv('raw/pasco/site_addresses.csv',dtype=str)
pa=pd.DataFrame(dict(pid=s.PARCEL,site=(s.ADDRESS_NUMBER.fillna('')+' '+s.STREET_NAME.fillna('')+' '+s.STREET_SUFFIX.fillna('')).str.strip(),zip=s.ZIP_CODE.str[:5],unit=s.UNIT_IDENTIFIER.fillna('')))
pa.to_pickle('norm/pasco_a.pkl')
s=pd.read_csv('raw/polk/FTP_CAMA/ftp_site.txt',dtype=str,encoding='latin-1')
f=lambda c:s[c].fillna('').str.strip()
po=pd.DataFrame(dict(pid=s.PARCEL_ID,site=(f('STR_NUM')+' '+f('STR_PFX')+' '+f('STR')+' '+f('STR_SFX')+' '+f('STR_SFX_DIR')).str.replace(r'\s+',' ',regex=True).str.strip(),zip=s.ZIP.str[:5],unit=f('STR_UNIT')))
po.to_pickle('norm/polk_a.pkl')
for c in ['pinellas','lee','marion','duval']:
    P=pd.read_pickle(f'norm/{c}_p.pkl'); P[['pid','site','zip']].assign(unit=P.get('unit','')).to_pickle(f'norm/{c}_a.pkl')
