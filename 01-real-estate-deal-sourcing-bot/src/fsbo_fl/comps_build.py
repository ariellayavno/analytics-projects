# Build per-county comp sales pools: qualified improved sales in last ~13 months joined with parcel attributes
import pandas as pd, numpy as np
out=[]
for c in ['pinellas','pasco','polk','lee','marion','duval']:
    P=pd.read_pickle(f'norm/{c}_p.pkl').drop_duplicates('pid').set_index('pid')
    S=pd.read_pickle(f'norm/{c}_s.pkl')
    end=S.date[S.date<=pd.Timestamp('2026-12-09')].max()
    S=S[(S.date>end-pd.Timedelta(days=365))&(S.date<=end)&(S.qual=='Q')&(S.vi.str.strip()=='I')&(S.price>=50000)]
    if c=='pinellas': S=S[S.multi!='Y']
    # drop multi-parcel sales (same date, price appearing on >1 parcel)
    dup=S.duplicated(['date','price'],keep=False)&S.duplicated(['date','price','grantee'] if c in('pinellas','polk') else ['date','price'],keep=False)
    S=S[~dup]
    S=S.join(P[['site','zip','use','use_desc','yr','eff','sqft','nbhd','lat','lon']],on='pid',how='inner')
    S=S[S.sqft>=400]
    S['ppsf']=S.price/S.sqft; S['end']=end
    print(c,len(S),end.date())
    out.append(S)
# Orange
O=pd.read_pickle('norm/orange_sales.pkl')
end=O.date.max()
O=O[(O.date>end-pd.Timedelta(days=365))&(O.SALE_DESCRIPTION=='SALE QUALIFIED AS RESULT OF DEED EXAMINATION')&(O.VAC_IMPR_CODE=='I')&(O.SALE_AMT>=50000)]
O=O[~O.duplicated(['date','SALE_AMT','GRANTEE'],keep=False)]
oo=pd.DataFrame(dict(county='Orange',pid=O.PARCEL,date=O.date,price=O.SALE_AMT,qual='Q',vi='I',site=O.SITUS,zip=O.ZIP_CODE,use=O.DOR_CODE,yr=pd.to_numeric(O.AYB,errors='coerce'),
   eff=pd.to_numeric(O.EYB,errors='coerce'),sqft=O.LIVING_AREA,nbhd=O.NBHD_CODE,x=O.X_COORD,y=O.Y_COORD,lat=np.nan,lon=np.nan))
oo=oo[oo.sqft>=400]; oo['ppsf']=oo.price/oo.sqft; oo['end']=end
print('orange',len(oo),end.date())
out.append(oo)
C=pd.concat(out,ignore_index=True); C['county']=C.county.str.title(); C.to_pickle('comps_pool.pkl')
print(C.groupby('county').size())
