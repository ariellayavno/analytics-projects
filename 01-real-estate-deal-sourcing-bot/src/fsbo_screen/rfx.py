import pandas as pd, numpy as np, io, json, time
from rf import rf
from an import hav, p
folios={90000021:'9000000033',90000025:'9000000001',90000026:'9000000034',90000027:'9000000035',90000020:'9000000036',90000028:'9000000037',90000023:'9000000038',90000029:'9000000039',90000024:'9000000040',90000030:'9000000041',90000031:'9000000042',90000022:'9000000002',90000032:'9000000043'}
out={}
for z,f in folios.items():
    sub=p[p.folio==f].iloc[0]
    code,t=rf(sub.lon,sub.lat,d=0.012,days=365)
    if code!=200: out[z]=dict(status=code); print(z,code); continue
    lines=t.split('\n'); df=pd.read_csv(io.StringIO(lines[0]+'\n'+'\n'.join(lines[2:])))
    df=df[df.PRICE.notna()&df['SQUARE FEET'].notna()]
    df['mi']=hav(sub.lat,sub.lon,df.LATITUDE,df.LONGITUDE)
    d=df[(df.mi<=1.0)&df['SQUARE FEET'].between(sub.heat_ar*.75,sub.heat_ar*1.25)&(df.PRICE>=100000)].copy()
    d['ppsf']=d.PRICE/d['SQUARE FEET']
    d=d[d.ppsf>=0.6*d.ppsf.median()] if len(d) else d
    out[z]=dict(status=200,n_all=len(df),n=len(d),med=d.ppsf.median() if len(d) else None,p75=d.ppsf.quantile(.75) if len(d) else None,dated=int(d['SOLD DATE'].notna().sum()))
    print(z,out[z]); time.sleep(1)
json.dump(out,open('rf_xcheck.json','w'),default=float)
