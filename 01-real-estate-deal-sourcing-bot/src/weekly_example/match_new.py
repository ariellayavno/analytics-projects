import pandas as pd, numpy as np, difflib, json, re
from addr import key, keyd, unit, norm
L=pd.DataFrame(json.load(open('listings_12.json')))
CM={'st_petersburg':'Pinellas','new_port_richey':'Pasco','lakeland':'Polk','jacksonville':'Duval','ocala':'Marion','cape_coral':'Lee','orlando':'Orange'}
L['county']=L.city.map(CM).fillna('Hillsborough')
L['street']=L.address.str.split(',').str[0].str.strip()
L['lzip']=L.address.str.extract(r'(\d{5})\s*$')[0]
L['k']=L.street.map(key); L['kd']=L.street.map(keyd); L['lunit']=L.street.map(unit)
print(L[['zpid','county','street','lzip']].to_string())
res=[]
for county in ['Pinellas','Polk','Duval','Marion','Lee']:
    P=pd.read_pickle(f'../../fsbo_fl/norm/{county.lower()}_p.pkl').drop_duplicates('pid').set_index('pid',drop=False)
    A=pd.read_pickle(f'../../fsbo_fl/norm/{county.lower()}_a.pkl'); A=A[A.site.fillna('')!=''].reset_index(drop=True)
    A['k']=A.site.map(key); A['kd']=A.site.map(keyd)
    ik=A.groupby('k').groups; ikd=A.groupby('kd').groups
    A['num']=A.k.str[0]; bynum=A.groupby('num').groups
    for i,r in L[L.county==county].iterrows():
        cand=list(ikd.get(r.kd,[])); how='exact'
        if not cand: cand=list(ik.get(r.k,[])); how='nodir'
        if not cand:
            c2=A.loc[list(bynum.get(r.k[0],[]))]
            if len(c2):
                sc=c2.k.str[1].map(lambda x: difflib.SequenceMatcher(None,x,r.k[1]).ratio())
                print('  fuzzy cands', r.street, c2.assign(sc=sc).sort_values('sc',ascending=False)[['pid','site','zip','sc']].head(5).to_string())
                if sc.max()>=0.6: cand=list(sc[sc==sc.max()].index); how=f'fuzzy{sc.max():.2f}'
        if not cand:
            res.append(dict(li=i,zpid=r.zpid,county=county,how='nomatch')); print('NOMATCH',r.zpid,r.address); continue
        C=A.loc[cand]
        z=C[C.zip==r.lzip]
        if len(z): C=z
        ls=set(norm(r.street)); C=C.assign(j=C.site.map(lambda x: len(set(norm(x))&ls)/max(1,len(set(norm(x))|ls))))
        C=C.sort_values('j',ascending=False)
        n=C.pid.nunique()
        for _,cc in C.drop_duplicates('pid').iterrows():
            pp=P.loc[cc.pid]
            print(f"  {r.zpid} {r.street} -> {how} pid={cc.pid} site={cc.site} {cc.zip} unit={cc.unit} j={cc.j:.2f} use={pp.use} {pp.use_desc} yr={pp.yr} sqft={pp.sqft} owner={pp.owner}")
        res.append(dict(li=i,zpid=r.zpid,county=county,how=how+('' if n==1 else f'/{n}cands'),pid=C.iloc[0].pid,matched_site=C.iloc[0].site))
pd.DataFrame(res).to_pickle('match_new.pkl')
