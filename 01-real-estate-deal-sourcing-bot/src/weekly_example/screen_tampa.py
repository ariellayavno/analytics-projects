import pandas as pd, numpy as np, json
T='../../fsbo_screen/'
p=pd.read_pickle(T+'p_ll.pkl'); s=pd.read_pickle(T+'s_slim.pkl')
q=s[(s.qu=='Q')&(s.vi=='I')&(s.s_amt>=30000)].sort_values(['folio','s_date']).copy()
end=pd.Timestamp('2026-09-17'); start=end-pd.Timedelta(days=365)
c=q[(q.s_date>start)&q.s_type.isin(['WD','FD','CD'])&q.heat_ar.gt(300)].copy()
c['ppsf']=c.s_amt/c.heat_ar
def hav(lat1,lon1,lat2,lon2):
    r=3958.8; a=np.radians
    d=np.sin(a(lat2-lat1)/2)**2+np.cos(a(lat1))*np.cos(a(lat2))*np.sin(a(lon2-lon1)/2)**2
    return 2*r*np.arcsin(np.sqrt(d))
L=pd.DataFrame(json.load(open('listings_12.json')))
L=L[L.city=='tampa']
F={'90000045':'9000000056','90000044':'9000000057'}
HX={'90000045':'YES','90000044':'NO'}
PUBOWN={k:'Example Owner' for k in F}
SALL=pd.read_pickle(T+'sales.pkl')
CAT={'01':'SFR','02':'Mobile home','04':'Condo','05':'Co-op','08':'Multi-family <10','03':'Multi-family 10+','00':'Vacant'}
rows=[]; COMPS={}
for i,l in L.iterrows():
    z=str(l.zpid); street=l.address.split(',')[0]; zipc=l.address[-5:]
    base=dict(li=i,zpid=l.zpid,address=l.address,city_county='Tampa / Hillsborough Co.',zip=zipc,type=l.type,beds=l.beds,baths=l.baths,sqft=l.sqft,asking=l.price,url=l.url,county='Hillsborough',city='Tampa')
    f=F[z]; sub=p[p.folio==f].iloc[0]
    h=SALL[SALL.folio==f].sort_values('s_date',ascending=False)
    hist=[(pd.Timestamp(d),a,f"{t}/{qq}") for d,a,t,qq in zip(h.s_date,h.s_amt,h.s_type,h.qu) if d is not None and pd.notna(d)]
    # add parcel-file sales not in sales file (e.g., recent 2026 deed)
    for k in (1,2,3):
        d=sub[f'sale{k}_date']
        if d is not None and pd.notna(d):
            d=pd.Timestamp(d)
            if not any(abs((d-x[0]).days)<3 for x in hist):
                hist.append((d,float(sub[f'sale{k}_prc'] or 0),f"{sub[f'sale{k}_deed']}/{sub[f'sale{k}_qual']}"))
    hist=sorted(hist,key=lambda x:x[0],reverse=True)
    hist_s='; '.join(f"{d:%m/%Y} ${a:,.0f} {tq}" for d,a,tq in hist[:4]) if hist else 'none on file'
    dor=str(sub.dor_c); ctype=CAT.get(dor[:2],f'Other ({dor})')
    if dor=='0106': ctype='SFR (townhouse-style)'
    sa=str(sub.site_addr).upper().split(' '); a1=str(sub.addr_1).upper().split(' ')
    occ= len(sa)>1 and len(a1)>1 and sa[0]==a1[0] and sa[1]==a1[1]
    mail=f"{sub.addr_1} {sub.city} {sub.state}".replace('  ',' ').strip()
    owner_status=('Owner-occupied (mailing = site)' if occ else f"Absentee (mailing: {mail})")+('; homestead exemption on file' if HX[z]=='YES' else '; no homestead exemption')+' [homestead from HCPA public property search]'
    yb=float(sub.act); eff=float(sub.eff) if sub.eff else yb; sq=float(sub.heat_ar)
    good=[x for x in hist if x[1]>100 and x[2].endswith('/Q')]
    last=good[0][0] if good else None
    longheld=(last is None) or (last.year<=2015)
    lh_note=f"last arm's-length sale {last:%m/%Y}" if last is not None else "no arm's-length sale on file"
    base.update(year_built=int(yb),year_built_source=f"HCPA parcel file (downloads.hcpafl.org parcels_12_09_2026), folio {f}",pa_parcel=f,
        pa_use_code=f"{dor} [{ctype}]",pa_owner=PUBOWN[z],owner_mailing=mail,owner_status=owner_status,pa_sqft=sq,pa_bd_ba=f"{sub.tbeds:.0f}/{sub.tbaths:g}",
        last_sales=hist_s,pa_just_value=sub.just,eff=eff,occ=occ,longheld=longheld,ctype=ctype)
    pool=c[(c.dor_c==dor)&(c.folio!=f)]
    for mi,tol in [(0.5,.2),(1.0,.25),(1.5,.3),(2.5,.3)]:
        x=pool[pool.heat_ar.between(sq*(1-tol),sq*(1+tol))].copy()
        x['dist']=hav(sub.lat,sub.lon,x.lat,x.lon); x=x[x.dist<=mi]
        if len(x)>=6: break
    if yb<2015: x=x[x.act<2015]
    n0=len(x)
    if len(x):
        med0=x.ppsf.median(); x=x[x.ppsf>=0.6*med0]
    n=len(x)
    desc=f'within {mi} mi, sqft ±{int(tol*100)}%'
    COMPS[l.zpid]=x.assign(site=x.site_addr if 'site_addr' in x else '')
    med=x.ppsf.median(); p75=x.ppsf.quantile(.75); wide=p75/med>1.30
    arv=round((med if wide else (med+p75)/2)*sq,-2); lo,hi=med*sq,p75*sq
    if yb>=1995: tier='Light'
    elif yb>=1970: tier='Medium'
    else: tier='Heavy' if eff<1995 else 'Medium'
    bump= longheld and tier!='Heavy'
    if bump: tier={'Light':'Medium','Medium':'Heavy'}[tier]
    rate={'Light':25,'Medium':40,'Heavy':60}[tier]; rep=round(rate*sq,-2)
    mao=round(0.7*arv-rep-10000,-2)
    ask=l.price; aa=ask/arv*100; gap=ask-mao; gp=gap/ask*100
    needs=[]
    if yb<1990: needs.append(f'built {int(yb)}')
    if longheld: needs.append('long-held ('+lh_note+')')
    if not occ: needs.append('absentee owner')
    flags=[]
    if l.sqft and sq and abs(l.sqft-sq)/sq>0.2: flags.append(f'Zillow sqft {l.sqft:.0f} vs HCPA {sq:.0f}')
    if ask<0.35*arv: flags.append('asking <35% of ARV - suspicious (auction start, lease-option, partial interest, or typo?) - verify')
    if wide: flags.append('wide comp spread (p75/median >1.3) - ARV set at median $/sf, lower confidence')
    rec=[g for g in good if g[0]>=pd.Timestamp('2024-06-01')]
    if rec and not occ: flags.append(f"bought {rec[0][0]:%m/%Y} for ${rec[0][1]:,.0f} - possibly an investor/flipper reselling")
    if n<6: flags.append(f'thin comps (n={n})')
    if dor=='0106': flags.append('HCPA DOR 0106 townhouse-style (fee-simple townhome lot, not condo-coded)')
    cdesc=(f"HCPA allsales file (downloads.hcpafl.org; qualified arm's-length improved sales 9/18/2025-9/17/2026): {n} comps, {desc}, same use code {dor}; "
           f"median ${med:.0f}/sf, p75 ${p75:.0f}/sf -> range ${lo:,.0f}-${hi:,.0f}; ARV = "+('median $/sf (wide spread)' if wide else 'midpoint of median & p75 $/sf')+' x HCPA heated sqft')
    base.update(arv=arv,arv_source=cdesc,repair=f"{tier} ~${rate}/sf x {sq:.0f} sf = ${rep:,.0f} (assumption: yr built {int(yb)}/eff {int(eff)}{', long-held bump' if bump else ''})",
      repair_cost=rep,mao=mao,ask_arv=round(aa,1),gap=round(gap,-2),gap_pct=round(gp,1),flags_s='; '.join(flags),needs='; '.join(needs),work_signal=bool(yb<1990 or longheld),
      arv_lo=round(lo,-2),arv_hi=round(hi,-2),comp_n=n,tier=tier,rate=rate,comp_desc=desc,med=med,p75=p75,bump=bump)
    rows.append(base)
R=pd.DataFrame(rows); R.to_pickle('screen_tampa.pkl'); pd.to_pickle(COMPS,'comps_tampa.pkl')
for _,r in R.iterrows():
  print(r.zpid,'|',r.address,'|',r.get('pa_use_code'),'| sf',r.get('pa_sqft'),'| yb',r.get('year_built'),'eff',r.get('eff'),'| ask',r.asking,'| arv',r.get('arv'),'| rep',r.get('repair_cost'),'| mao',r.get('mao'),'| a/a',r.get('ask_arv'),'| gap',r.get('gap_pct'))
  print('    needs:',r.get('needs'),'| flags:',r.get('flags_s'),'| n',r.get('comp_n'),r.get('comp_desc'), '| med',r.get('med'),'p75',r.get('p75'))
  print('    ',r.get('owner_status'),'| sales:',r.get('last_sales'),'| owner:',r.get('pa_owner'), '| repair:', r.get('repair'), '| just', r.pa_just_value)
for k,x in COMPS.items():
    cols=[c_ for c_ in ['s_date','site_addr','s_amt','heat_ar','act','ppsf','dist','dor_c'] if c_ in x]
    print(k); print(x.sort_values('dist')[cols].round(2).to_string())
