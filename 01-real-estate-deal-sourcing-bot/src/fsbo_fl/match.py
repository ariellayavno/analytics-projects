import pandas as pd, numpy as np, difflib
from addr import key, keyd, unit, norm
L=pd.read_pickle('listings.pkl')
L['street']=L.address.str.split(',').str[0].str.strip()
L['lzip']=L.address.str.extract(r'(\d{5})\s*$')[0]
L['k']=L.street.map(key); L['kd']=L.street.map(keyd); L['lunit']=L.street.map(unit)
res=[]
for county in ['Pinellas','Pasco','Polk','Lee','Marion','Duval']:
    P=pd.read_pickle(f'norm/{county.lower()}_p.pkl').set_index('pid',drop=False)
    A=pd.read_pickle(f'norm/{county.lower()}_a.pkl'); A=A[A.site.fillna('')!=''].reset_index(drop=True)
    A['k']=A.site.map(key); A['kd']=A.site.map(keyd)
    A['sqft']=A.pid.map(P.sqft)
    ik=A.groupby('k').groups; ikd=A.groupby('kd').groups
    A['num']=A.k.str[0]; bynum=A.groupby('num').groups
    for i,r in L[L.county==county].iterrows():
        cand=list(ikd.get(r.kd,[])); how='exact'
        if not cand: cand=list(ik.get(r.k,[])); how='nodir'
        if not cand:
            c2=A.loc[list(bynum.get(r.k[0],[]))]; c2=c2[c2.zip==r.lzip]
            if len(c2):
                sc=c2.k.str[1].map(lambda x: difflib.SequenceMatcher(None,x,r.k[1]).ratio())
                if sc.max()>=0.6: cand=list(sc[sc==sc.max()].index); how=f'fuzzy{sc.max():.2f}'
        if not cand: res.append(dict(li=i,county=county,how='nomatch')); continue
        C=A.loc[cand]
        z=C[C.zip==r.lzip]
        if len(z): C=z
        if r.lunit:
            u=C[C.unit.fillna('').astype(str).str.upper().str.replace('#','').str.strip()==r.lunit]
            if len(u): C=u
        ls=set(norm(r.street)); C=C.assign(j=C.site.map(lambda x: len(set(norm(x))&ls)/max(1,len(set(norm(x))|ls))))
        C=C[C.j==C.j.max()].sort_values('sqft',ascending=False)
        n=C.pid.nunique()
        res.append(dict(li=i,county=county,how=how+('' if n==1 else f'/{n}cands'),pid=C.iloc[0].pid,matched_site=C.iloc[0].site,j=C.iloc[0].j))
R=pd.DataFrame(res); R.to_pickle('match6.pkl')
print(R.how.value_counts())
M=R.merge(L[['street','lzip','price']],left_on='li',right_index=True)
print(M[~M.how.eq('exact')].to_string())
