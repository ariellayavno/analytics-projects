from build import *
import pickle, json
import warnings; warnings.filterwarnings('ignore')
ev=pickle.load(open('ev.pkl','rb')); rfx=json.load(open('rf_xcheck.json'))
Ld={x['zpid']:x for x in L}
def lastsale(sub):
    out=[]
    for i in (1,2,3):
        d=sub.get(f'sale{i}_date'); 
        if pd.notna(d) and d is not None:
            out.append(f"{d} ${sub[f'sale{i}_prc']:,.0f} {sub[f'sale{i}_deed']}/{sub[f'sale{i}_qual'] or '-'}")
    return '; '.join(out[:2]) if out else 'none on file'
# Listing-level manual verdict notes were omitted from this public copy.
# Remaining valued listings are scored with the same public screen rules used
# in the Florida pipeline: asking vs ARV, MAO gap, and a needs-work signal.
rows=[]
for x in L:
    z=x['zpid']; zc,sub=hcpa_info[z]
    mo=re.match(r'(.*?),\s*(\d{5})',x['address'])
    addr=mo.group(1); zipc=mo.group(2)
    base=dict(zpid=z,address=addr+', Tampa, FL',zip=zipc,type=x['type'],beds=x['beds'],baths=x['baths'],sqft=x['sqft'],asking=x['price'],url=x['url'])
    if sub is not None:
        base.update(year_built=int(sub.act) if sub.act else '',year_built_source=f"HCPA parcel file (downloads.hcpafl.org parcels_12_09_2026), folio {sub.folio}",hcpa_folio=sub.folio,hcpa_use_code=sub.dor_c,
          hcpa_owner=sub.owner,owner_mailing=f"{sub.addr_1} {sub.city} {sub.state}".strip(),hcpa_sqft=sub.heat_ar,hcpa_bd_ba=f"{sub.tbeds:.0f}/{sub.tbaths:g}",last_sales=lastsale(sub),hcpa_just_value=sub.just,
          owner_status=('Owner-occupied (mailing=site)' if homestead(sub)[0] else 'Absentee/other mailing')+('; homestead-size exemption likely' if homestead(sub)[1] else '; no exemption gap seen')+' [inferred; parcel file has no exemption field]')
    else:
        base.update(year_built='',year_built_source='No HCPA real-property parcel at this address',hcpa_folio='',hcpa_use_code='',hcpa_owner='',owner_mailing='',hcpa_sqft='',hcpa_bd_ba='',last_sales='',hcpa_just_value='',owner_status='n/a')
    if z in excl:
        base.update(arv='',arv_source='n/a (hard exclude, not valued)',repair='',repair_cost='',mao='',ask_arv='',gap='',verdict='Drop',reason=excl[z].replace('Hard exclude: ','').replace('Drop: ',''))
    else:
        e=ev[z]; arv=(e['arv']+e['arv_c'])/2; mao=.7*arv-e['rep']-10000
        r=rfx.get(str(z),{}); rtxt=''
        if r.get('n',0)>=4: rtxt=f"; Redfin CSV x-check (sold<=365d, n={r['n']}, undated public-record+MLS): ${r['med']:.0f}-{r['p75']:.0f}/sf"
        elif r.get('status')==200: rtxt=f"; Redfin CSV x-check too thin (n={r.get('n',0)})"
        zest=f"; Zestimate {x['zestimate']:,}" if x.get('zestimate') else ''
        base.update(arv=round(arv,-2),
          arv_source=f"HCPA allsales file (qualified arm's-length improved sales 9/18/2025-9/17/2026): {e['n']} comps within {e['mi']} mi, +/-{int(e['tol']*100)}% heated sf, same use code; $/sf median ${e['med']*0+e['arv_c']/sub.heat_ar:.0f} / 75th pct ${e['arv']/sub.heat_ar:.0f} x {sub.heat_ar:.0f} sf; ARV = midpoint (range ${e['arv_c']:,.0f}-${e['arv']:,.0f}); 'renovated' proxied by upper half of $/sf (HCPA has no condition data){rtxt}{zest}",
          repair=f"{e['tier']} ~${e['rate']}/sf x {sub.heat_ar:.0f} sf = ${e['rep']:,.0f} (assumption: by yr built {int(sub.act)}/eff {int(sub.eff)}{', long-held bump' if e['longheld'] and e['tier']!='Light' else ''})",
          repair_cost=e['rep'],mao=round(mao,-2),ask_arv=round(x['price']/arv*100,1),gap=round(x['price']-mao,-2))
        aa=x['price']/arv*100; gp=(x['price']-mao)/x['price']*100
        needs=[]
        if sub.act and sub.act<1990: needs.append(f'built {int(sub.act)}')
        if e.get('longheld'): needs.append('long-held')
        if aa<=90 and gp<=30 and needs: verdict='Shortlist'
        elif aa<=90 and needs and gp<=45: verdict='Maybe'
        else: verdict='Drop'
        reason=(f"{'; '.join(needs) if needs else 'no age/long-hold signal'}. "
                f"Ask ${x['price']:,.0f} = {aa:.0f}% of ARV; MAO ${mao:,.0f} is {gp:.0f}% below ask.")
        base.update(verdict=verdict,reason=reason)
    rows.append(base)
df=pd.DataFrame(rows)
df['vo']=df.verdict.map({'Shortlist':0,'Maybe':1,'Drop':2})
df=df.sort_values(['vo','zpid'],na_position='last').drop(columns=['vo']).reset_index(drop=True)
df['rank']=range(1,len(df)+1)
cols=['zpid','address','zip','type','beds','baths','sqft','year_built','asking','arv','arv_source','repair','mao','ask_arv','gap','verdict','reason','url','rank','year_built_source','repair_cost','hcpa_folio','hcpa_use_code','hcpa_owner','owner_mailing','owner_status','hcpa_sqft','hcpa_bd_ba','last_sales','hcpa_just_value']
ren={'year_built':'year built','asking':'asking','arv':'ARV estimate','arv_source':'ARV source(s)','repair':'repair tier & estimate','mao':'MAO','ask_arv':'asking/ARV %','gap':'asking-MAO gap','verdict':'verdict','reason':'reason'}
df=df[cols].rename(columns=ren)
df.to_csv('../FSBO_Screen.csv',index=False)
print(df[['zpid','address','verdict','ARV estimate','MAO','asking/ARV %','asking-MAO gap']].to_string())
print(df.verdict.value_counts(), len(df))
