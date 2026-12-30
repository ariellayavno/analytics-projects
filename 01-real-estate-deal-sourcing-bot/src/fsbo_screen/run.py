import pandas as pd, numpy as np, json
from an import *
folios={
 90000021:'9000000033',90000025:'9000000001',90000026:'9000000034',90000027:'9000000035',90000020:'9000000036',
 90000028:'9000000037',90000023:'9000000038',90000029:'9000000039',90000024:'9000000040',90000030:'9000000041',
 90000031:'9000000042',90000022:'9000000002',90000032:'9000000043',
}
L={x['zpid']:x for x in json.load(open('../zillow_fsbo_tampa.json'))['results']}
res={}
for z,f in folios.items():
    sub=p[p.folio==f].iloc[0]; dors=(sub.dor_c,)
    for mi,tol in [(0.5,.2),(1.0,.25),(1.5,.3),(2.5,.3)]:
        _,x=comps(f,mi,tol,dors)
        if len(x)>=6: break
    # exclude subject-specific new construction comps (act>=2020) unless subject new
    if sub.act<2015: x=x[x.act<2015]
    ppsf=x.ppsf
    flips=x[x.flip]
    res[z]=dict(n=len(x),mi=mi,tol=tol,med=ppsf.median(),p75=ppsf.quantile(.75),p25=ppsf.quantile(.25),nflip=len(flips),flipmed=flips.ppsf.median() if len(flips) else None)
    print('\n',z,L[z]['address'],'ask',L[z]['price'],'hcpa sf',sub.heat_ar,'act',sub.act,'eff',sub.eff,'dor',sub.dor_c)
    print(' ',res[z])
    print(x.sort_values('mi')[['s_date','site_addr','s_amt','heat_ar','ppsf','act','eff','flip','mi']].head(12).to_string())
