import pandas as pd, numpy as np, json
T=pd.read_pickle('screen_tampa.pkl'); O=pd.read_pickle('screen_other.pkl')
R=pd.concat([T,O],ignore_index=True)
assert len(R)==12 and R.zpid.nunique()==12
R['flags_s']=R['flags_s'].fillna('')
TYPE={'90000044':'TOWNHOUSE'}
R['type']=R.zpid.map(lambda z: TYPE.get(z,'SINGLE_FAMILY'))
BADGE=dict((str(x['zpid']),x['badge']) for x in json.load(open('listings_12.json')))
def verdict(r):
    aa,gp=r.ask_arv,r.gap_pct
    if aa<=90 and gp<=30 and r.work_signal: v='Shortlist'
    elif aa<=90 and r.work_signal and gp<=45: v='Maybe'
    else: v='Drop'
    if v=='Drop':
        if aa>90: rc='Asking >90% of ARV'
        elif not r.work_signal: rc='No needs-work signal'
        else: rc='MAO >45% below asking'
    else: rc=v
    return v,rc
vv=R.apply(verdict,axis=1); R['verdict']=[v for v,_ in vv]; R['reason_code']=[c for _,c in vv]
def rs(r):
    needs=r.needs if r.needs else 'no age/long-hold/absentee signal'
    if not r.work_signal and r.needs: needs+=' (absentee only - not a needs-work signal)'
    base=f"{needs}. Ask ${r.asking:,.0f} = {r.ask_arv:.0f}% of ARV; MAO ${r.mao:,.0f} is {r.gap_pct:.0f}% below ask."+(f" Flags: {r.flags_s}." if r.flags_s else '')
    s=f"Drop - {r.reason_code}: {base}" if r.verdict=='Drop' else f"{r.verdict}: {base}"
    return s
R['reason_full']=R.apply(rs,axis=1)
R.loc[R.county=='Marion','arv_source']=R.loc[R.county=='Marion','arv_source']+' [lower confidence: Marion sales files carry month only and fewer qualified sales]'
R['vo']=R.verdict.map({'Shortlist':0,'Maybe':1,'Drop':2})
R=R.sort_values(['vo','gap_pct','ask_arv'],na_position='last').reset_index(drop=True); R['rank']=range(1,len(R)+1)
def num(x):
    if x is None or (isinstance(x,float) and np.isnan(x)) or x=='': return ''
    return x
out=pd.DataFrame({'zpid':R.zpid.astype(int),'address':R.address,'city/county':R.city_county,'zip':R.zip.astype(int),'type':R.type,'beds':R.beds.astype(float),'baths':R.baths,'sqft':R.sqft.astype(float),
 'year built':R.year_built.apply(lambda x: '' if x is None or (isinstance(x,float) and np.isnan(x)) or x=='' else str(int(float(x)))),'asking':R.asking,'ARV estimate':R.arv,'ARV source(s)':R.arv_source,'repair tier & estimate':R.repair,'MAO':R.mao,'asking/ARV %':R.ask_arv,
 'asking-MAO gap':R.gap,'verdict':R.verdict,'reason':R.reason_full,'url':R.url,'rank':R['rank'],'year_built_source':R.year_built_source,'repair_cost':R.repair_cost,
 'pa_parcel':R.pa_parcel,'pa_use_code':R.pa_use_code,'pa_owner':R.pa_owner,'owner_mailing':R.owner_mailing,'owner_status':R.owner_status,'pa_sqft':R.pa_sqft,'pa_bd_ba':R.pa_bd_ba,
 'last_sales':R.last_sales,'pa_just_value':R.pa_just_value})
out['pa_parcel']=out.pa_parcel.apply(lambda x: "'"+str(x) if isinstance(x,str) and x else x)
expected_cols=['zpid','address','city/county','zip','type','beds','baths','sqft','year built','asking','ARV estimate','ARV source(s)','repair tier & estimate','MAO','asking/ARV %','asking-MAO gap','verdict','reason','url','rank','year_built_source','repair_cost','pa_parcel','pa_use_code','pa_owner','owner_mailing','owner_status','pa_sqft','pa_bd_ba','last_sales','pa_just_value']
assert list(out.columns)==expected_cols
out.to_csv('../screened_new.csv',index=False,lineterminator='\n')
# append rows: sheet column order = csv columns; ranks continue after last sheet rank 190
def jv(v):
    if v is None: return ''
    if isinstance(v,float) and np.isnan(v): return ''
    if isinstance(v,(np.integer,)): return int(v)
    if isinstance(v,(np.floating,)): return float(v)
    return v
rows=[]
for _,r in out.iterrows():
    row=[jv(r[c]) for c in out.columns]
    row[22]=str(r['pa_parcel']).lstrip("'")
    row[19]=int(r['rank'])+190
    rows.append(row)
json.dump(rows,open('../append_rows.json','w'),indent=1)
# tracker rows
tr=[]
for _,r in R[R.verdict.isin(['Shortlist','Maybe'])].iterrows():
    pr='High' if r.verdict=='Shortlist' else 'Low'
    lab='Shortlist' if r.verdict=='Shortlist' else 'Maybe'
    direction='below' if r.mao<=r.asking else 'ABOVE'
    street=r.address.split(',')[0]
    flags=[x for x in [r.needs, r.flags_s, r.owner_status] if x]
    flags.append(f"PA parcel {r.pa_parcel}; last sales: {r.last_sales}")
    if r.zpid=='90000049':
        flags.append("Caution: ARV may be overstated; verify comparable sales")
    src={'Hillsborough':'HCPA','Duval':'Duval County PA','Pinellas':'Pinellas County PA','Polk':'Polk County PA','Marion':'Marion County PA','Orange':'Orange County PA'}[r.county]
    note=(f"Zillow FSBO: {r.url} | {pr} priority – {lab}: asking ~{r.ask_arv:.0f}% of ARV, MAO ~${r.mao/1000:,.0f}k (MAO ~{r.gap_pct:.0f}% {direction} asking). | Flags: "
          + "; ".join(flags)+f". | ARV/repairs are estimates – verify (ARV range ${r.arv_lo/1000:,.0f}k–${r.arv_hi/1000:,.0f}k from {src} qualified sold comps, n={int(r.comp_n)}"
          + (", Census-geocoded" if r.county in ('Duval','Polk','Pasco') else '')+f"; repairs = {r.tier.lower()} ~${r.rate}/sf assumption).")
    tr.append({'Lead ID':'','Date Added':'12/21/2026','Property Address':street,'City':r.city,'State':'FL','Zip':str(r.zip),'Owner Name':r.pa_owner,'Phone':'',
      'Lead Source':'FSBO','Beds':int(r.beds),'Baths':int(r.baths),'Sq Ft':int(r.sqft),'Year Built':int(r.year_built),'Condition':'','Motivation':'',
      'Asking Price':int(r.asking),'ARV':int(r.arv),'Est. Repairs':int(r.repair_cost),'Wholesale Fee':10000,'MAO':int(r.mao),'Offer Amount':'','Offer Date':'',
      'Offer Status':'Not Contacted','Notes':note})
json.dump(tr,open('../tracker_rows.json','w'),indent=1)
R.to_pickle('screen_weekly_final.pkl')
# summary
L=[]
L.append('FSBO weekly screen - 12/21/2026 - 12 genuinely new Zillow FSBO listings (3 of the 15 new zpids were already in Deal Tracker FSBO-001/002/003 and were skipped)')
L.append('Method: last week pipeline (county PA match, qualified comps nearby/similar sqft/same use, ARV = midpoint median & p75 $/sf x PA heated sqft, repairs by age + long-held bump, MAO = 70% ARV - repairs - $10,000).')
L.append('')
for _,r in R.iterrows():
    rc = r.reason_code if r.verdict=='Drop' else r.verdict
    why = {'Asking >90% of ARV':f"asking {r.ask_arv:.0f}% of ARV (>90%)", 'No needs-work signal':'no needs-work signal', 'MAO >45% below asking':f"MAO {r.gap_pct:.0f}% below asking (>45%)"}.get(rc,'')
    if r.verdict!='Drop': why=f"asking {r.ask_arv:.0f}% of ARV, MAO {r.gap_pct:.0f}% below asking, needs work"
    if r.zpid=='90000049': why+='; ARV may be overstated - verify'
    if r.zpid=='90000047': why+='; recent investor purchase'
    if not r.work_signal: why+='; built '+str(r.year_built)+', not long-held'
    L.append(f"{r.address} | asking ${r.asking:,.0f} | county type {r.pa_use_code} | built {r.year_built} | {r.pa_sqft:,.0f} sf (PA) | ARV ${r.arv:,.0f} | repairs ${r.repair_cost:,.0f} | MAO ${r.mao:,.0f} | asking/ARV {r.ask_arv:.1f}% | {r.verdict}{' - '+r.reason_code if r.verdict=='Drop' else ''} | {why}")
L.append('')
vc=R.verdict.value_counts()
L.append(f"Counts: Shortlist {vc.get('Shortlist',0)}, Maybe {vc.get('Maybe',0)}, Drop {vc.get('Drop',0)}. All 12 matched to a county PA record. None were condo/mobile/vacant land per county records.")
open('../summary.txt','w').write('\n'.join(L)+'\n')
print('\n'.join(L))
print(json.dumps(tr,indent=1))
