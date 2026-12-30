"""Load Duval County Property Appraiser real-estate files from raw/duval/. External county downloads are required and are not included in this repository."""
import pandas as pd, numpy as np
f="raw/duval/re/DCPAO REAL ESTATE PIPE DELIMITED TEXT UNCERTIFIED AS OF 12-01-2026.txt"
P={};O={};S={};B={};U={};X={};SA=[]
with open(f,encoding='latin-1') as fh:
    for line in fh:
        t=line[:5]
        if t not in ('00001','00003','00004','00005','00007','00015','00017'): continue
        r=line.rstrip('\r\n').split('|')
        k=r[1]
        if t=='00001': P[k]=(r[7],r[9],r[10],r[12],r[14],r[17],r[24])  # mail1, city, state, use, subname, nbhd, just
        elif t=='00003':
            if k not in O: O[k]=r[3]
            elif len(O[k])<80 and r[2]=='2': O[k]+=' / '+r[3]
        elif t=='00004':
            if k not in S: S[k]=r
        elif t=='00005':
            if r[2]=='1' and k not in B: B[k]=(r[3],r[4],r[8],r[9],r[12])
        elif t=='00007':
            if r[2]=='1': U.setdefault(k,{})[r[3]]=r[5]
        elif t=='00015':
            if r[4]=='HX': X[k]='HX'
        elif t=='00017':
            SA.append((k,r[6],r[7],r[8],r[3],r[-3],r[-1]))
rows=[]
for k,v in P.items():
    s=S.get(k); b=B.get(k,('','','','','')); u=U.get(k,{})
    site=' '.join(x.strip() for x in (s[2],s[3],s[4],s[5]) if x and x.strip() and x.strip()!='0') if s else ''
    if s and s[2].strip()=='0': site=''
    rows.append(dict(county='Duval',pid=k,parcel_disp=k,site=site,zip=(s[8][:5] if s else ''),unit=(s[6] if s else ''),city=(s[7] if s else ''),use=v[3],use_desc=b[1],
      yr=b[2],eff=b[3],sqft=b[4],units=np.nan,beds=u.get('BR'),baths=u.get('BT'),owner=O.get(k,''),mail1=v[0],mailcity=v[1],mailstate=v[2],nbhd=v[5],just=v[6],
      hx=X.get(k,''),lat=np.nan,lon=np.nan,legal=v[4],parcel_type=b[0],cond=''))
out=pd.DataFrame(rows)
for c in ['yr','eff','sqft','beds','baths','just']: out[c]=pd.to_numeric(out[c],errors='coerce')
out.to_pickle('norm/duval_p.pkl')
sa=pd.DataFrame(SA,columns=['pid','qc','vi','deed','grantor','date','price'])
so=pd.DataFrame(dict(county='Duval',pid=sa.pid,date=pd.to_datetime(sa.date,format='%m/%d/%Y',errors='coerce'),price=pd.to_numeric(sa.price,errors='coerce'),
   qual=np.where(sa.qc.isin(['01','02','03']),'Q','U'),vi=sa.vi,deed=sa.deed,grantor=sa.grantor,grantee='',multi=sa.qc))
so.to_pickle('norm/duval_s.pkl')
r=so[so.date>='2025-12-01']
print(out.shape,so.shape,so.date.max(),r.multi.value_counts().head(8).to_dict(),out.use.value_counts().head(8).to_dict(),out.site.head(3).tolist())
