from build import *
import warnings; warnings.filterwarnings('ignore')
Ld={x['zpid']:x for x in L}
cand=[z for z in Ld if z not in excl]
ev={}
for z in cand:
    zc,sub=hcpa_info[z]; x=Ld[z]
    dors=(sub.dor_c,)
    for mi,tol in [(0.5,.2),(1.0,.25),(1.5,.3),(2.5,.3)]:
        _,cc=comps(sub.folio,mi,tol,dors)
        cc=cc[cc.act<2020]
        cc=cc[cc.s_amt>=100000]
        if len(cc): cc=cc[cc.ppsf>=0.6*cc.ppsf.median()]
        if len(cc)>=6: break
    sf=sub.heat_ar
    med,p75=cc.ppsf.median(),cc.ppsf.quantile(.75)
    arv=p75*sf; arv_c=med*sf
    tn,rate,rep,lh,last=tier(sub,sf)
    ask=x['price']
    mao=0.7*arv-rep-10000; mao_c=0.7*arv_c-rep-10000
    oe,ex=homestead(sub)
    ev[z]=dict(sub=sub,n=len(cc),mi=mi,tol=tol,med=med,p75=p75,arv=arv,arv_c=arv_c,tier=tn,rate=rate,rep=rep,longheld=lh,last=last,mao=mao,mao_c=mao_c,ask=ask,own_occ=oe,exempt=ex,cc=cc)
    print(f"{z} {x['address'][:28]:28} ask {ask:>7,.0f} sf {sf:.0f}/{x['sqft']} yr {sub.act}/{sub.eff} n={len(cc)}@{mi}mi ARV {arv:>8,.0f} (med {arv_c:>8,.0f}) ask/ARV {ask/arv:.2f} rep {tn} {rep:,.0f} MAO {mao:>8,.0f} (cons {mao_c:>8,.0f}) gap {ask-mao:,.0f} ({(ask-mao)/ask:.0%}) lh={lh} last={last} occ={oe} ex={ex} owner={sub.owner[:25]}")
import pickle; pickle.dump({k:{kk:vv for kk,vv in v.items() if kk!='cc'} for k,v in ev.items()},open('ev.pkl','wb'))
