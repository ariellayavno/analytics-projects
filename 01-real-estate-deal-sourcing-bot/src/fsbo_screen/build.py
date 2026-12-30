import pandas as pd, numpy as np, json, re
from an import *
L=json.load(open('../zillow_fsbo_tampa.json'))['results']
rfx=json.load(open('rf_xcheck.json'))
p['sa']=p.site_addr.fillna('').str.upper().str.replace(r'\s+',' ',regex=True)
def match(addr):
    m=re.match(r'(.*?),\s*(\d{5})',addr); a=m.group(1).upper(); z=m.group(2)
    base=re.split(r' (?:#|APT|UNIT)',a)[0]
    q=p[(p.site_zip.fillna('').str[:5]==z)&(p.sa.str.startswith(base))]
    um=re.search(r'(?:#|APT|UNIT) ?(\w+)$',a)
    if um and len(q)>1:
        q2=q[q.sa.str.endswith(um.group(1))]
        if len(q2): q=q2
    return z,(q.iloc[0] if len(q) else None)
def tier(sub,sf):
    act=sub.act; eff=sub.eff
    if act>=1995: t=0
    elif act>=1970: t=1
    else: t=2 if eff<1995 else 1
    # long-held bump
    ds=[sub[k] for k in ('sale1_date','sale2_date','sale3_date') if pd.notna(sub[k])]
    pr=[(sub[f'sale{i}_date'],sub[f'sale{i}_prc']) for i in (1,2,3) if pd.notna(sub[f'sale{i}_date']) and sub[f'sale{i}_prc']>100]
    last=max(pr)[0] if pr else None
    longheld=(last is None) or (last.year<=2015)
    t2=min(t+ (1 if longheld and t<2 else 0),2)
    rate=[25,40,60][t2]; name=['Light','Medium','Heavy'][t2]
    return name,rate,sf*rate,longheld,last
def homestead(sub):
    own_occ = re.sub(r'\W','',str(sub.addr_1).upper()).startswith(re.sub(r'\W','',sub.sa.split(' ')[0]+(' '.join(sub.sa.split(' ')[1:3]))))  if False else None
    sa=str(sub.site_addr).upper().split(' '); a1=str(sub.addr_1).upper().split(' ')
    own_occ = len(sa)>1 and len(a1)>1 and sa[0]==a1[0] and sa[1]==a1[1]
    exempt = (sub.asd_val is not None and sub.tax_val is not None and sub.asd_val-sub.tax_val>=25000)
    return own_occ,exempt
excl={}
# Hard excludes that do not depend on listing-level notes.
# Property-specific manual exclusions from the private working copy were omitted
# from this public repository.
for x in L:
    z=x['zpid']; t=x['type']; pr=x['price']
    if pr>600000: excl[z]=f"Hard exclude: asking ${pr:,.0f} > $600k (luxury/poor wholesale-buyer fit)"
    if str(t).upper() in {'CONDO','TOWNHOUSE','MANUFACTURED','LOT','LAND'}:
        excl[z]=f"Hard exclude: listing type {t} is outside the single-family screen"
rows=[]
hcpa_info={}
for x in L:
    z=x['zpid']; zc,sub=match(x['address'])
    hcpa_info[z]=(zc,sub)
    if sub is None:
        excl.setdefault(z, 'Hard exclude: no Hillsborough parcel match at this address')
json.dump({str(k):v for k,v in excl.items()},open('excl.json','w'),indent=1)
if __name__=='__main__': print(len(excl))
