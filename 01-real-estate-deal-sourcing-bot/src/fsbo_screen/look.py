from build import *
import sys
pd.set_option('display.width',250)
Ld={x['zpid']:x for x in L}
for z in [int(a) for a in sys.argv[1:]]:
    zc,sub=hcpa_info[z]
    print('\n##',Ld[z]['address'],sub.heat_ar,sub.act,sub.tunits,sub.tbldgs)
    _,cc=comps(sub.folio,0.5,.25,(sub.dor_c,))
    cc=cc[cc.act<2020]
    print(cc.sort_values('ppsf')[['s_date','site_addr','s_amt','heat_ar','ppsf','act','eff','tbeds','flip','pq_amt','mi']].to_string())
