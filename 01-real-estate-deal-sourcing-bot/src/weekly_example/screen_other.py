import pandas as pd, numpy as np, re, json
FL='../../fsbo_fl/'
L=pd.DataFrame(json.load(open('listings_12.json')))
CM={'st_petersburg':'Pinellas','lakeland':'Polk','jacksonville':'Duval','ocala':'Marion','orlando':'Orange'}
L['county']=L.city.map(CM)
M=pd.read_pickle('match_new.pkl').set_index('zpid')
C=pd.read_pickle(FL+'comps_pool.pkl')
G=pd.read_pickle('geo_ext.pkl').dropna(subset=['lat']).drop_duplicates('id').set_index('id')
MG=pd.read_pickle('marion_gis_geo.pkl')
_k=C.county+'|'+C.pid
_m=C.county.isin(['Polk','Duval'])
C.loc[_m,'lat']=_k[_m].map(G.lat); C.loc[_m,'lon']=_k[_m].map(G.lon)
mm=C.county=='Marion'
C.loc[mm,'lat']=C.loc[mm,'pid'].map(lambda p: MG.get(p,(np.nan,np.nan))[0]); C.loc[mm,'lon']=C.loc[mm,'pid'].map(lambda p: MG.get(p,(np.nan,np.nan))[1])
P={c:pd.read_pickle(FL+f'norm/{c.lower()}_p.pkl').drop_duplicates('pid').set_index('pid') for c in ['Pinellas','Polk','Marion','Duval']}
S={c:pd.read_pickle(FL+f'norm/{c.lower()}_s.pkl') for c in ['Pinellas','Polk','Marion']}
SRC={'Pinellas':'Pinellas County PA raw database files (pcpao.gov)','Polk':'Polk County PA FTP CAMA files (polkflpa.gov)',
 'Marion':'Marion County PA data + 2025/2026 sales files (pa.marion.fl.us)',
 'Duval':'Duval County PA (Jacksonville) real-estate & sales data files 12/01/2026 (coj.net)','Orange':'Orange County PA public GIS parcel & sales layers (ocpafl.org)'}
DUV={}
want=set(M[M.county=='Duval'].pid)
with open(FL+"raw/duval/sales/DCPAO REAL ESTATE SALES FIXED FORMAT TEXT FILE 12-01-2026.txt",encoding='latin-1') as fh:
    for l in fh:
        if l[:5]=='00003' and l[5:16] in want:
            k=l[5:16]; grantee=l[22:72].strip(); qc=l[88:90]; vi=l[90]; deed=l[91:93]
            d=pd.to_datetime(l[95:105].strip(),format='%m/%d/%Y',errors='coerce'); price=pd.to_numeric(l[137:].strip(),errors='coerce')
            DUV.setdefault(k,set()).add((d,price,qc,vi,deed,grantee))
OSJ=json.load(open('orange_subj.json'))[0]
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
COMPS={}
def comps(county,sub):
    pool=C[(C.county==county)&(C.use==sub['use'])&(C.pid!=sub['pid'])]
    if sub['yr'] and sub['yr']<2018: pool=pool[~(pool.yr>=2020)]
    if county=='Duval':
        th='TOWNHOUSE' in str(sub.get('use_desc',''))
        pool=pool[pool.use_desc.fillna('').str.contains('TOWNHOUSE')==th]
    sq=sub['sqft']
    if county=='Orange': d=np.hypot(pool.x-sub['x'],pool.y-sub['y'])/5280
    else: d=hav(sub['lat'],sub['lon'],pool.lat,pool.lon)
    pool=pool.assign(dist=d); pool=pool[pool.dist.notna()]
    for r,t in [(0.5,.20),(1.0,.25),(1.5,.30),(2.5,.30)]:
        c=pool[(pool.dist<=r)&(pool.sqft.between(sq*(1-t),sq*(1+t)))]
        if len(c)>=6: break
    desc=f'within {r} mi, sqft ±{int(t*100)}%'+(' (Census-geocoded)' if county in ('Pasco','Polk','Duval') else '')+(' (Marion PA GIS parcel centroids)' if county=='Marion' else '')
    if len(c)==0: return None
    med=c.ppsf.median(); c=c[c.ppsf>=0.6*med]
    if len(c)<3: return dict(n=len(c),desc=desc,low=True,med=c.ppsf.median() if len(c) else np.nan,p75=c.ppsf.quantile(.75) if len(c) else np.nan,c=c)
    return dict(n=len(c),desc=desc,low=len(c)<6,med=c.ppsf.median(),p75=c.ppsf.quantile(.75),c=c)
rows=[]
for i,l in L[L.county.notna()].iterrows():
    county=l.county; street=l.address.split(',')[0]; city=l.address.split(',')[1].strip()
    base=dict(li=i,zpid=l.zpid,address=l.address,city_county=f'{city} / {county} Co.',zip=re.search(r'(\d{5})$',l.address).group(1),type=l.type,beds=l.beds,baths=l.baths,
              sqft=l.sqft,asking=l.price,url=l.url,county=county,city=city)
    if county=='Orange':
        o=OSJ
        sub=dict(pid=o['PARCEL'],parcel_disp=o['PARCEL'],site=o['SITUS'],zip=o['SITUS_ZIP'],use=o['DOR_CODE'],use_desc=o['MKTIDX'],yr=o['AYB'],eff=o['EYB'],sqft=o['LIVING_AREA'],
                 beds=o['BEDS'],baths=o['BATH'],owner=o['NAME1']+((' / '+o['NAME2']) if o['NAME2'] else ''),mail1=o['ADD1'],mailcity=o['CITY'],mailstate=o['STATE'],
                 just=o['TOTAL_MKT'],hx=o['EXEMPT_CODE'],x=o['X_COORD'],y=o['Y_COORD'])
        hist=[(pd.to_datetime(o['SALE_DATE'],unit='ms'),o['SALE_ADJ_VALUE'],o['QUAL_CODE'])]
        m=None
    else:
        m=M.loc[l.zpid]; p=P[county].loc[m.pid]; sub=p.to_dict(); sub['pid']=m.pid
        if county=='Duval':
            h=sorted(DUV.get(m.pid,[]),key=lambda x:(x[0] if pd.notna(x[0]) else pd.Timestamp('1900')),reverse=True)
            hist=[(d,a,(qc if qc not in ('01','02','03') else qc+' Q')) for d,a,qc,vi,deed,g in h]
            qual_ok=lambda h: h[2].endswith(' Q')
        elif county=='Marion':
            hh=S[county][S[county].pid==m.pid]; hist=[(d,a,f"{dd}{' Q' if qq=='Q' else ' U'}") for d,a,qq,dd in zip(hh.date,hh.price,hh.qual,hh.deed)]
        else:
            hh=S[county][S[county].pid==m.pid]; hist=[(d,a,qq) for d,a,qq in zip(hh.date,hh.price,hh.qual)]
    if county!='Duval': qual_ok=lambda h: str(h[2]).endswith('Q')
    hist=sorted([h for h in hist if pd.notna(h[0])],key=lambda x:x[0],reverse=True)
    hist_s='; '.join(f"{d:%m/%Y} ${a:,.0f}{(' '+str(qq)) if qq else ''}" for d,a,qq in hist[:4]) if hist else 'none on file'
    for k in ['yr','eff','sqft','beds','baths','just']:
        try: sub[k]=float(sub.get(k)) if sub.get(k) not in (None,'') else np.nan
        except: sub[k]=np.nan
    ctype=cat(county,sub['use'])
    mail=str(sub.get('mail1') or '')
    occ=same(mail,sub.get('site'))
    if county=='Duval' and not occ:
        # mailing like 'WESCH BL D' typo: compare number + first letters
        occ = re.sub(r'[^A-Z0-9]','',mail.upper())[:8]==re.sub(r'[^A-Z0-9]','',str(sub.get('site')).upper())[:8]
    hx=str(sub.get('hx') or '').strip()
    hxflag= hx not in ('','0','0.0','nan','No','NO','N','None')
    if county=='Polk': hxnote='; homestead not in Polk PA file'
    else: hxnote='; homestead exemption on file' if hxflag else '; no homestead exemption'
    owner_status=('Owner-occupied (mailing = site)' if occ else f"Absentee (mailing: {mail}, {sub.get('mailcity','')} {sub.get('mailstate','')})")+hxnote
    yb=sub['yr']; eff=sub['eff'] if not np.isnan(sub['eff']) else yb
    good=[h for h in hist if h[1] is not None and h[1]>100 and qual_ok(h)]
    allpaid=[h for h in hist if h[1] is not None and h[1]>100]
    hist_complete= county not in ('Pinellas','Marion','Orange')
    last=good[0][0] if good else None
    longheld = (last is not None and last.year<=2015) or (last is None and hist_complete)
    if county=='Pinellas' and last is None: lh_note='no sale since 2021 (Pinellas file starts 2021)'
    elif county=='Orange' and last is None: lh_note='no qualified sale in OCPA sales layer'
    else: lh_note=f"last sale {last:%m/%Y}" if last is not None else 'no arms-length sale on file'
    base.update(year_built=int(yb) if not np.isnan(yb) else '',year_built_source=f"{SRC[county]} (parcel {sub['parcel_disp']})",pa_parcel=str(sub['parcel_disp']),
       pa_use_code=f"{sub['use']} {sub.get('use_desc','') if county not in ('Marion',) else ''}".strip()+f" [{ctype}]",
       pa_owner=sub.get('owner'),owner_mailing=f"{mail}, {sub.get('mailcity','')} {sub.get('mailstate','')}",owner_status=owner_status,pa_sqft=sub['sqft'],
       pa_bd_ba=f"{'' if np.isnan(sub['beds']) else int(sub['beds'])}/{'' if np.isnan(sub['baths']) else sub['baths']:g}" if not (np.isnan(sub['beds']) and np.isnan(sub['baths'])) else 'n/a in PA file',
       last_sales=hist_s,pa_just_value=sub['just'],eff=eff,match_how=(m.how if m is not None else 'orange GIS situs'),occ=occ,longheld=longheld,ctype=ctype,hist_all=hist)
    excl=None
    if ctype in ('Condo','Co-op','Hotel/condo-hotel'): excl=('Condo/co-op (PA use code)',f'PA use code {sub["use"]} = {ctype}; Zillow labeled it {l.type}. Condos excluded.')
    elif ctype in ('Mobile home','Mobile home park'): excl=('Mobile home / MH park',f'PA use code {sub["use"]} = {ctype}. Manufactured homes excluded.')
    elif ctype.startswith('Vacant') or np.isnan(sub['sqft']) or sub['sqft']<300: excl=('No house on PA roll (vacant/new)',f'PA shows use {sub["use"]} ({ctype}) with no heated sqft - lot or brand-new build not yet on roll; cannot comp.')
    elif ctype.startswith('Other'): excl=('Non-residential use code',f'PA use code {sub["use"]} is not a residential house code.')
    if excl:
        base.update(verdict='Drop',reason_code=excl[0],reason=excl[1]+f' Owner: {sub.get("owner")}.'); rows.append(base); continue
    if county in ('Polk','Duval'):
        g=G.lat.get(county+'|'+sub['pid']); sub['lat']=g; sub['lon']=G.lon.get(county+'|'+sub['pid'])
    if county=='Marion':
        sub['lat'],sub['lon']=MG[sub['pid']]
    cp=comps(county,sub)
    if cp is None or cp['n']<3:
        base.update(verdict='Drop',reason_code='Too few comps',reason=f'Fewer than 3 qualified comps found ({cp["desc"] if cp else "none"}); ARV not estimable from PA sales.'); rows.append(base); continue
    COMPS[l.zpid]=cp['c']
    sq=sub['sqft']; wide=cp['p75']/cp['med']>1.30
    arv=round((cp['med'] if wide else (cp['med']+cp['p75'])/2)*sq,-2)
    lo,hi=cp['med']*sq,cp['p75']*sq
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
    if l.type=='MULTI_FAMILY' or ctype.startswith('Multi'): flags.append('multi-family')
    cdesc=f"{SRC[county]}: {cp['n']} qualified improved sales, {cp['desc']}, use {sub['use']}, last 12 mo to {C[C.county==county].end.iloc[0]:%m/%d/%Y}; median ${cp['med']:.0f}/sf, p75 ${cp['p75']:.0f}/sf -> range ${lo:,.0f}-${hi:,.0f}; ARV = "+('median $/sf (wide spread)' if wide else 'midpoint of median & p75 $/sf')+' x PA heated sqft'
    base.update(arv=arv,arv_source=cdesc,repair=f"{tier} ~${rate}/sf x {sq:.0f} sf = ${rep:,.0f} (assumption: yr built {int(yb)}/eff {int(eff)}{', long-held bump' if bump else ''})",
      repair_cost=rep,mao=mao,ask_arv=round(aa,1),gap=round(gap,-2),gap_pct=round(gp,1),flags_s='; '.join(flags),needs='; '.join(needs),work_signal=bool(yb<1990 or longheld),
      arv_lo=round(lo,-2),arv_hi=round(hi,-2),comp_n=cp['n'],tier=tier,rate=rate,comp_desc=cp['desc'],med=cp['med'],p75=cp['p75'],bump=bump)
    rows.append(base)
R=pd.DataFrame(rows); R.to_pickle('screen_other.pkl')
pd.to_pickle(COMPS,'comps_other.pkl')
pd.set_option('display.width',300); pd.set_option('display.max_colwidth',100)
for _,r in R.iterrows():
  print(r.zpid,'|',r.address,'|',r.get('pa_use_code'),'| sf',r.get('pa_sqft'),'| yb',r.get('year_built'),'eff',r.get('eff'),'| ask',r.asking,'| arv',r.get('arv'),'| rep',r.get('repair_cost'),'| mao',r.get('mao'),'| a/a',r.get('ask_arv'),'| gap',r.get('gap_pct'), '| work', r.get('work_signal'))
  print('    needs:',r.get('needs'),'| flags:',r.get('flags_s'),'| n',r.get('comp_n'),r.get('comp_desc'), '| med',r.get('med'),'p75',r.get('p75'))
  print('    ',r.get('owner_status'),'| sales:',r.get('last_sales'),'| owner:',r.get('pa_owner'), '| repair:', r.get('repair'),'| bd/ba',r.get('pa_bd_ba'),'| just',r.get('pa_just_value'), '|', r.get('match_how'))
for k,x in COMPS.items():
    cols=[c_ for c_ in ['date','site','price','sqft','yr','ppsf','dist','nbhd','zip'] if c_ in x]
    print(k); print(x.sort_values('dist')[cols].round(2).to_string())
