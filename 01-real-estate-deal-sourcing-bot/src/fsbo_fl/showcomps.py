import pandas as pd, numpy as np, sys
exec(open('screen.py').read().split('rows=[]')[0])
R=pd.read_pickle('screen.pkl')
for li in map(int,sys.argv[1:]):
    r=R[R.li==li].iloc[0]; county=r.county
    if county=='Orange':
        o=OS.loc[li]; sub=o.to_dict()
    else:
        sub=P[county].loc[M.loc[li,'pid']].to_dict(); sub['pid']=M.loc[li,'pid']; sub['x']=sub['y']=np.nan
    for k in ['yr','eff','sqft']: sub[k]=float(sub[k]) if sub[k] not in (None,'') else np.nan
    cp=comps(county,sub)
    print('\n##',r.address,'sqft',sub['sqft'],'yr',sub['yr'],'nbhd',sub['nbhd'],cp['desc'])
    print(cp['c'][['site','zip','date','price','sqft','yr','ppsf','dist']].sort_values('date').to_string())
