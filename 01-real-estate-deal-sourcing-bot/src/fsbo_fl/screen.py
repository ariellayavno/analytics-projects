import pandas as pd, numpy as np, re, json
L=pd.read_pickle('listings.pkl'); M=pd.read_pickle('match6.pkl').set_index('li')
C=pd.read_pickle('comps_pool.pkl')
G=pd.read_pickle('geo/geo.pkl').dropna(subset=['lat']).set_index('id')
_k=C.county+'|'+C.pid
_m=C.county.isin(['Pasco','Polk','Marion','Duval'])
C.loc[_m,'lat']=_k[_m].map(G.lat); C.loc[_m,'lon']=_k[_m].map(G.lon)
OS=pd.read_pickle('norm/orange_subj.pkl').set_index('li')
DH=pd.read_pickle('norm/duval_subj_hist.pkl')
P={c:pd.read_pickle(f'norm/{c.lower()}_p.pkl').drop_duplicates('pid').set_index('pid') for c in ['Pinellas','Pasco','Polk','Lee','Marion','Duval']}
S={c:pd.read_pickle(f'norm/{c.lower()}_s.pkl') for c in ['Pinellas','Pasco','Polk','Lee','Marion']}
SRC={'Pinellas':'Pinellas County PA raw database files (pcpao.gov)','Pasco':'Pasco County PA FTP data (pascopa.com)','Polk':'Polk County PA FTP CAMA files (polkflpa.gov)',
 'Lee':'Lee County PA parcel data file LCPA2611 (leepa.org)','Marion':'Marion County PA data + 2025/2026 sales files (pa.marion.fl.us)',
 'Duval':'Duval County PA (Jacksonville) real-estate & sales data files 12/01/2026 (coj.net)','Orange':'Orange County PA public GIS parcel & sales layers (ocpafl.org)'}
def dor2(county,code):
    code=str(code or '').strip()
    if not code.isdigit(): return -1
    if len(code)==5: return int(code[:3])
    if len(code)==4: return int(code[:2])
    return int(code)
def cat(county,code):
    d=dor2(county,code)
    return {1:'SFR',2:'Mobile home',4:'Condo',5:'Co-op',8:'Multi-family <10',3:'Multi-family 10+',0:'Vacant',28:'Mobile home park',39:'Hotel/condo-hotel',10:'Vacant commercial'}.get(d,f'Other ({code})')
def hav(lat1,lon1,lat2,lon2):
    R=3958.8; p=np.pi/180
    a=np.sin((lat2-lat1)*p/2)**2+np.cos(lat1*p)*np.cos(lat2*p)*np.sin((lon2-lon1)*p/2)**2
    return 2*R*np.arcsin(np.sqrt(a))
def same(a,b):
    a=re.sub(r'[^A-Z0-9]','',str(a or '').upper()); b=re.sub(r'[^A-Z0-9]','',str(b or '').upper())
    return a!='' and (a==b or a[:10]==b[:10])
def comps(county,sub):
    pool=C[(C.county==county)&(C.use==sub['use'])&(C.pid!=sub['pid'])]
    if sub['yr'] and sub['yr']<2018: pool=pool[~(pool.yr>=2020)]
    if county=='Duval':
        th='TOWNHOUSE' in str(sub.get('use_desc',''))
        pool=pool[pool.use_desc.fillna('').str.contains('TOWNHOUSE')==th]
    sq=sub['sqft']; tiers=[]
    radius=county in ('Pinellas','Lee','Orange')
    if county in ('Pasco','Polk','Marion','Duval'):
        g=G.lat.get(county+'|'+sub['pid'])
        if g is not None and not pd.isna(g):
            sub['lat']=g; sub['lon']=G.lon[county+'|'+sub['pid']]; radius=True
    if radius:
        if county=='Orange': d=np.hypot(pool.x-sub['x'],pool.y-sub['y'])/5280
        else: d=hav(sub['lat'],sub['lon'],pool.lat,pool.lon)
        pool=pool.assign(dist=d); pool=pool[pool.dist.notna()]
        tiers=[(0.5,.20),(1.0,.25),(1.5,.30),(2.5,.30)]
        for r,t in tiers:
            c=pool[(pool.dist<=r)&(pool.sqft.between(sq*(1-t),sq*(1+t)))]
            if len(c)>=6: break
        desc=f'within {r} mi, sqft ±{int(t*100)}%'+(' (Census-geocoded)' if county in ('Pasco','Polk','Marion','Duval') else '')
    else:
        pool=pool.assign(dist=np.nan)
        yb=sub['yr'] if not np.isnan(sub['yr']) else 1980
        for lvl,t,yt,need in [('nbhd',.20,99,6),('nbhd',.30,99,5),('zip',.25,20,6),('zip',.35,25,6),('zip',.35,40,3)]:
            key=sub['nbhd'] if lvl=='nbhd' else sub['zip']
            c=pool[(pool[lvl]==key)&(pool.sqft.between(sq*(1-t),sq*(1+t)))&((pool.yr-yb).abs().le(yt)|pool.yr.isna())]
            if len(c)>=need: break
        desc=(f"same PA neighborhood {sub['nbhd']}" if lvl=='nbhd' else f"same zip {sub['zip']}, yr built ±{yt}")+f", sqft ±{int(t*100)}%"
    if len(c)==0: return None
    med=c.ppsf.median(); c=c[c.ppsf>=0.6*med]
    if len(c)<3: return dict(n=len(c),desc=desc,low=True,med=c.ppsf.median() if len(c) else np.nan,p75=c.ppsf.quantile(.75) if len(c) else np.nan,c=c)
    return dict(n=len(c),desc=desc,low=len(c)<6,med=c.ppsf.median(),p75=c.ppsf.quantile(.75),c=c)
rows=[]
for i,l in L.iterrows():
    county=l.county; street=l.address.split(',')[0]; city=l.address.split(',')[1].strip()
    base=dict(li=i,zpid=l.zpid,address=l.address,city_county=f'{city} / {county} Co.',zip=re.search(r'(\d{5})$',l.address).group(1),type=l.type,beds=l.beds,baths=l.baths,
              sqft=l.sqft,asking=l.price,url=l.url,county=county,city=city)
    sub=None; hist=None
    if county=='Orange':
        if i in OS.index:
            o=OS.loc[i]; sub=o.to_dict(); sub['pid']=o.pid
            h=pd.read_pickle('norm/orange_subj_sales.pkl'); h=h[h.PARCEL==o.pid]
            hist=[(d,a,'') for d,a in zip(h.date,h.SALE_AMT)]
            if o.last_sale_date: hist.append((pd.to_datetime(o.last_sale_date,unit='ms'),o.last_sale_amt,o.last_q))
    else:
        m=M.loc[i] if i in M.index else None
        if m is not None and isinstance(m.get('pid'),str) and not str(m.how).startswith('fuzzy'):
            p=P[county].loc[m.pid]; sub=p.to_dict(); sub['pid']=m.pid; sub['x']=sub['y']=np.nan; sub['how']=m.how
            if county=='Duval':
                h=DH[DH.pid==m.pid]; hist=[(d,a,q) for d,a,q in zip(h.date,h.price,h.qc)]
            else:
                h=S[county][S[county].pid==m.pid]; hist=[(d,a,q) for d,a,q in zip(h.date,h.price,h.qual)]
    if sub is None:
        base.update(verdict='Drop',reason_code='No PA parcel match',reason=f'Could not match "{street}" to a {county} County PA parcel/site address. Low-priced unmatched listings here are typically homes inside a mobile-home/land-lease park (no separate parcel) or new addresses; not screened - verify manually if interested.')
        rows.append(base); continue
    hist=sorted([h for h in hist if pd.notna(h[0])],key=lambda x:x[0],reverse=True)
    hist_s='; '.join(f"{d:%m/%Y} ${a:,.0f}{(' '+q) if q else ''}" for d,a,q in hist[:4]) if hist else 'none on file'
    for k in ['yr','eff','sqft','beds','baths','just']:
        try: sub[k]=float(sub.get(k)) if sub.get(k) not in (None,'') else np.nan
        except: sub[k]=np.nan
    ctype=cat(county,sub['use'])
    mail=str(sub.get('mail1') or '')
    occ=same(mail,sub.get('site')); hx=str(sub.get('hx') or '').strip()
    hxflag= hx not in ('','0','0.0','nan','No','NO','N','None') 
    owner_status=('Owner-occupied (mailing = site)' if occ else f"Absentee (mailing: {mail}, {sub.get('mailcity','')} {sub.get('mailstate','')})")+('; homestead exemption on file' if hxflag else '; no homestead exemption')
    yb=sub['yr']; eff=sub['eff'] if not np.isnan(sub['eff']) else yb
    good=[h for h in hist if h[1]>100]
    hist_complete= county not in ('Pinellas','Marion','Orange')
    last=good[0][0] if good else None
    longheld = (last is not None and last.year<=2015) or (last is None and hist_complete)
    if county=='Pinellas' and last is None: lh_note='no sale since 2021 (Pinellas file starts 2021)'
    else: lh_note=f"last sale {last:%m/%Y}" if last is not None else 'no arms-length sale on file'
    base.update(year_built=int(yb) if not np.isnan(yb) else '',year_built_source=f"{SRC[county]} (parcel {sub['parcel_disp']})",pa_parcel=str(sub['parcel_disp']),pa_use_code=f"{sub['use']} {sub.get('use_desc','') if county!='Marion' else ''}".strip()+f" [{ctype}]",
       pa_owner=sub.get('owner'),owner_mailing=f"{mail}, {sub.get('mailcity','')} {sub.get('mailstate','')}",owner_status=owner_status,pa_sqft=sub['sqft'],
       pa_bd_ba=f"{'' if np.isnan(sub['beds']) else int(sub['beds'])}/{'' if np.isnan(sub['baths']) else sub['baths']:g}" if not (np.isnan(sub['beds']) and np.isnan(sub['baths'])) else 'n/a in PA file',
       last_sales=hist_s,pa_just_value=sub['just'])
    # hard excludes
    unit_listing=bool(re.search(r'\b(APT|UNIT|#)',street.upper()))
    excl=None
    if ctype in ('Condo','Co-op','Hotel/condo-hotel'): excl=('Condo/co-op (PA use code)',f'PA use code {sub["use"]} = {ctype}; Zillow labeled it {l.type}. Condos excluded.')
    elif ctype in ('Mobile home','Mobile home park'): excl=('Mobile home / MH park',f'PA use code {sub["use"]} = {ctype}. Manufactured homes excluded.')
    elif ctype.startswith('Vacant') or np.isnan(sub['sqft']) or sub['sqft']<300: excl=('No house on PA roll (vacant/new)',f'PA shows use {sub["use"]} ({ctype}) with no heated sqft - lot or brand-new build not yet on roll; cannot comp.')
    elif ctype.startswith('Other'): excl=('Non-residential use code',f'PA use code {sub["use"]} is not a residential house code.')
    if excl:
        base.update(verdict='Drop',reason_code=excl[0],reason=excl[1]+f' Owner: {sub.get("owner")}.'); rows.append(base); continue
    cp=comps(county,sub)
    if cp is None or cp['n']<3:
        base.update(verdict='Drop',reason_code='Too few comps',reason=f'Fewer than 3 qualified comps found ({cp["desc"] if cp else "none"}); ARV not estimable from PA sales.'); rows.append(base); continue
    sq=sub['sqft']; wide=cp['p75']/cp['med']>1.30
    arv=round((cp['med'] if wide else (cp['med']+cp['p75'])/2)*sq,-2)
    lo,hi=cp['med']*sq,cp['p75']*sq
    # repair tier
    if yb>=1995: tier='Light'
    elif yb>=1970: tier='Medium'
    else: tier='Heavy' if eff<1995 else 'Medium'
    bump = longheld and tier!='Heavy'
    if bump: tier={'Light':'Medium','Medium':'Heavy'}[tier]
    rate={'Light':25,'Medium':40,'Heavy':60}[tier]; rep=round(rate*sq,-2)
    mao=round(0.7*arv-rep-10000,-2)
    ask=l.price; aa=ask/arv*100; gap=ask-mao; gp=gap/ask*100
    needs=[]
    if yb<1990: needs.append(f'built {int(yb)}')
    if longheld: needs.append('long-held ('+lh_note+')')
    if not occ: needs.append('absentee owner')
    flags=[]
    if l.sqft and sq and abs(l.sqft-sq)/sq>0.2: flags.append(f'Zillow sqft {l.sqft:.0f} vs PA {sq:.0f}')
    if ask<0.35*arv: flags.append('asking <35% of ARV - suspicious (auction start, lease-option, partial interest, or typo?) - verify')
    if wide: flags.append('wide comp spread (p75/median >1.3) - ARV set at median $/sf, lower confidence')
    rec=[h for h in good if h[0]>=pd.Timestamp('2024-06-01')]
    if rec and not occ: flags.append(f"bought {rec[0][0]:%m/%Y} for ${rec[0][1]:,.0f} - possibly an investor/flipper reselling")
    if cp['low']: flags.append(f'thin comps (n={cp["n"]})')
    if unit_listing: flags.append('listing has a unit # - confirm not a condo/attached unit')
    if l.type=='MULTI_FAMILY' or ctype.startswith('Multi'): flags.append('multi-family')
    cdesc=f"{SRC[county]}: {cp['n']} qualified improved sales, {cp['desc']}, use {sub['use']}, last 12 mo to {C[C.county==county].end.iloc[0]:%m/%d/%Y}; median ${cp['med']:.0f}/sf, p75 ${cp['p75']:.0f}/sf -> range ${lo:,.0f}-${hi:,.0f}; ARV = "+('median $/sf (wide spread)' if wide else 'midpoint of median & p75 $/sf')+' x PA heated sqft'
    if aa<=90 and gp<=30 and needs: v='Shortlist'
    elif aa<=90 and needs and gp<=45: v='Maybe'
    else: v='Drop'
    if v=='Shortlist' and any('suspicious' in f for f in flags): v='Maybe'
    if v=='Drop':
        if aa>90: rc='Asking >90% of ARV'
        elif not needs: rc='No needs-work signal'
        else: rc='MAO >45% below asking'
    else: rc=v
    reason=f"{'; '.join(needs) if needs else 'no age/long-hold/absentee signal'}. Ask ${ask:,.0f} = {aa:.0f}% of ARV; MAO ${mao:,.0f} is {gp:.0f}% below ask."+(f" Flags: {'; '.join(flags)}." if flags else '')
    base.update(arv=arv,arv_source=cdesc,repair=f"{tier} ~${rate}/sf x {sq:.0f} sf = ${rep:,.0f} (assumption: yr built {int(yb)}/eff {int(eff)}{', long-held bump' if bump else ''})",
      repair_cost=rep,mao=mao,ask_arv=round(aa,1),gap=round(gap,-2),gap_pct=round(gp,1),verdict=v,reason_code=rc,reason=reason,flags='; '.join(flags),needs='; '.join(needs),
      arv_lo=round(lo,-2),arv_hi=round(hi,-2),comp_n=cp['n'],tier=tier)
    rows.append(base)
R=pd.DataFrame(rows); R.to_pickle('screen.pkl')
print(R.verdict.value_counts()); print(R.reason_code.value_counts())
pd.set_option('display.width',250)
print(R[R.verdict!='Drop'][['county','address','asking','arv','mao','ask_arv','gap_pct','comp_n','verdict','needs','flags']].to_string())
