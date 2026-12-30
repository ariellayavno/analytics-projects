import argparse
import os
from pathlib import Path

import pandas as pd, numpy as np

HERE = Path(__file__).resolve().parent
DEFAULT_OUT = HERE.parents[1] / "outputs" / "FSBO_Screen_Florida.csv"


def parse_args():
    parser = argparse.ArgumentParser(description="Write the Florida FSBO screen CSV from screen.pkl.")
    parser.add_argument(
        "-i",
        "--input",
        default=os.environ.get("FSBO_SCREEN_PKL", str(HERE / "screen.pkl")),
        help="Input pickle from screen.py (default: screen.pkl beside this script, or FSBO_SCREEN_PKL).",
    )
    parser.add_argument(
        "-o",
        "--output",
        default=os.environ.get("FSBO_SCREEN_CSV", str(DEFAULT_OUT)),
        help="Output CSV path (default: outputs/FSBO_Screen_Florida.csv, or FSBO_SCREEN_CSV).",
    )
    return parser.parse_args()


args = parse_args()
R=pd.read_pickle(args.input)
R['vo']=R.verdict.map({'Shortlist':0,'Maybe':1,'Drop':2})
R=R.sort_values(['vo','gap_pct','ask_arv'],na_position='last').reset_index(drop=True); R['rank']=range(1,len(R)+1)
R.loc[R.county=='Marion','arv_source']=R.loc[R.county=='Marion','arv_source']+' [lower confidence: Marion sales files carry month only and fewer qualified sales]'
def rs(r):
    if r.verdict=='Drop': return f"Drop - {r.reason_code}: {r.reason}"
    return f"{r.verdict}: {r.reason}"
R['reason_full']=R.apply(rs,axis=1)
R['physical_need']=R.needs.fillna('').str.contains('built|long-held')
R['to_tracker']=(R.verdict=='Shortlist')|((R.verdict=='Maybe')&R.physical_need)
out=pd.DataFrame({'zpid':R.zpid,'address':R.address,'city/county':R.city_county,'zip':R.zip,'type':R.type,'beds':R.beds,'baths':R.baths,'sqft':R.sqft,
 'year built':R.year_built,'asking':R.asking,'ARV estimate':R.arv,'ARV source(s)':R.arv_source,'repair tier & estimate':R.repair,'MAO':R.mao,'asking/ARV %':R.ask_arv,
 'asking-MAO gap':R.gap,'verdict':R.verdict,'reason':R.reason_full,'url':R.url,'rank':R['rank'],'year_built_source':R.year_built_source,'repair_cost':R.repair_cost,
 'pa_parcel':R.pa_parcel,'pa_use_code':R.pa_use_code,'pa_owner':R.pa_owner,'owner_mailing':R.owner_mailing,'owner_status':R.owner_status,'pa_sqft':R.pa_sqft,'pa_bd_ba':R.pa_bd_ba,
 'last_sales':R.last_sales,'pa_just_value':R.pa_just_value})
out_path = Path(args.output).expanduser().resolve()
out_path.parent.mkdir(parents=True, exist_ok=True)
out.to_csv(out_path,index=False)
# sheet version: parcel as text
o2=out.copy(); o2['pa_parcel']=o2.pa_parcel.apply(lambda x: "'"+x if isinstance(x,str) and x else x)
sheet_path = out_path.with_name(out_path.stem + '_sheet.csv')
o2.to_csv(sheet_path,index=False)
R.to_pickle(HERE / 'screen_final.pkl')
print('saved', out_path)
print(out.verdict.value_counts()); print(R[R.to_tracker][['rank','county','address','verdict','asking','arv','mao','repair_cost','ask_arv','gap_pct']].to_string())
print(R[R.verdict=='Drop'].reason_code.value_counts())
