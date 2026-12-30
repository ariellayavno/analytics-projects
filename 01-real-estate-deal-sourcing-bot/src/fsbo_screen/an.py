import pandas as pd, numpy as np, json, re, sys
pd.set_option('display.width',250); pd.set_option('display.max_columns',30)
p=pd.read_pickle('p_ll.pkl'); s=pd.read_pickle('s_slim.pkl')
q=s[(s.qu=='Q')&(s.vi=='I')&(s.s_amt>=30000)].sort_values(['folio','s_date']).copy()
q['pq_date']=q.groupby('folio').s_date.shift(1); q['pq_amt']=q.groupby('folio').s_amt.shift(1)
q['flip']=((q.s_date-q.pq_date).dt.days<=600)&(q.pq_amt<0.8*q.s_amt)
end=pd.Timestamp('2026-09-17'); start=end-pd.Timedelta(days=365)
c=q[(q.s_date>start)&q.s_type.isin(['WD','FD','CD'])&q.heat_ar.gt(300)].copy()
c['ppsf']=c.s_amt/c.heat_ar
def hav(lat1,lon1,lat2,lon2):
    r=3958.8; a=np.radians
    d=np.sin(a(lat2-lat1)/2)**2+np.cos(a(lat1))*np.cos(a(lat2))*np.sin(a(lon2-lon1)/2)**2
    return 2*r*np.arcsin(np.sqrt(d))
def comps(folio,miles=1.0,tol=0.2,dors=('0100',)):
    sub=p[p.folio==folio].iloc[0]
    x=c[c.dor_c.isin(dors)&(c.folio!=folio)&c.heat_ar.between(sub.heat_ar*(1-tol),sub.heat_ar*(1+tol))].copy()
    x['mi']=hav(sub.lat,sub.lon,x.lat,x.lon); x=x[x.mi<=miles]
    return sub,x
if __name__=='__main__':
    folios=dict(a='9000000001')
    sub,x=comps('9000000001')
    print(sub[['site_addr','heat_ar','act','eff','lat','lon']]); print(len(x))
    print(x[['s_date','site_addr','s_amt','heat_ar','ppsf','act','eff','flip','pq_amt','mi']].sort_values('ppsf').to_string())
