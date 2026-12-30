import argparse
import datetime as dt
import os
from pathlib import Path

from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.worksheet.datavalidation import DataValidation
from openpyxl.formatting.rule import FormulaRule, CellIsRule
from openpyxl.workbook.defined_name import DefinedName
from openpyxl.chart import BarChart, Reference
from openpyxl.comments import Comment

HERE = Path(__file__).resolve().parent
DEFAULT_OUTFILE = HERE.parents[1] / "outputs" / "Wholesaling_Deal_Tracker.xlsx"


def parse_outfile():
    parser = argparse.ArgumentParser(description="Build the 6-tab wholesaling deal tracker workbook.")
    parser.add_argument(
        "-o",
        "--output",
        default=os.environ.get("TRACKER_OUTFILE", str(DEFAULT_OUTFILE)),
        help="Output .xlsx path (default: outputs/Wholesaling_Deal_Tracker.xlsx next to this project, or TRACKER_OUTFILE).",
    )
    args = parser.parse_args()
    outfile = Path(args.output).expanduser().resolve()
    outfile.parent.mkdir(parents=True, exist_ok=True)
    return outfile


OUTFILE = str(parse_outfile())
NAVY="1F3864"; HDR=PatternFill("solid",fgColor=NAVY); HF=Font(bold=True,color="FFFFFF")
EXF=PatternFill("solid",fgColor="FFF2CC"); EXFONT=Font(italic=True,color="7F6000")
INPUT=PatternFill("solid",fgColor="E2EFDA"); OUT=PatternFill("solid",fgColor="DDEBF7")
thin=Side(style="thin",color="BFBFBF"); BOX=Border(left=thin,right=thin,top=thin,bottom=thin)
MONEY='$#,##0;[Red]-$#,##0;"-"'; DATE='mm/dd/yyyy'; PCT='0%'
N=500
today=dt.date.today(); d=lambda k: today+dt.timedelta(days=k)

wb=Workbook()
def header(ws,cols,widths,row=1):
    for i,(c,w) in enumerate(zip(cols,widths),1):
        x=ws.cell(row=row,column=i,value=c); x.fill=HDR; x.font=HF; x.border=BOX
        x.alignment=Alignment(horizontal="center",vertical="center",wrap_text=True)
        ws.column_dimensions[x.column_letter].width=w
    ws.row_dimensions[row].height=32
def dv_list(ws,ref,rng,prompt=None):
    v=DataValidation(type="list",formula1=ref,allow_blank=True,showErrorMessage=True)
    v.error="Pick a value from the dropdown list (edit lists on the Settings sheet)."; v.errorTitle="Invalid entry"
    if prompt: v.prompt=prompt; v.showInputMessage=True
    ws.add_data_validation(v); v.add(rng)
def fmt(ws,col,f,r1=2,r2=N+1):
    for r in range(r1,r2+1): ws[f"{col}{r}"].number_format=f
def put_examples(ws,rows,skip=()):
    for i,row in enumerate(rows):
        for j,v in enumerate(row,1):
            c=ws.cell(row=2+i,column=j)
            if v is not None: c.value=v
            c.font=EXFONT
            if j not in skip: c.fill=EXF

# ---------------- Settings ----------------
st=wb.active; st.title="Settings"
st["A1"]="SETTINGS"; st["A1"].font=Font(bold=True,size=14,color=NAVY)
st["A3"]="MAO % (rule)"; st["B3"]=0.70; st["B3"].number_format=PCT
st["C3"]="Used in the MAO formula on Leads & Offers (ARV × this % − Repairs − Fee)."
st["A4"]="Follow-up cadence (days)"; st["B4"]=3
st["C4"]="Reference only – suggested days between SMS follow-ups."
for c in ("B3","B4"): st[c].fill=INPUT; st[c].border=BOX; st[c].font=Font(bold=True)
for c in ("A3","A4"): st[c].font=Font(bold=True)
lists={
 "LeadSource":["Absentee","Vacant","Pre-foreclosure","Probate","Tax Delinquent","Tired Landlord","Expired Listing","Code Violation","Driving for Dollars","Referral","Other"],
 "Condition":["Excellent","Good","Fair","Needs Work","Major Rehab","Teardown"],
 "Motivation":[1,2,3,4,5],
 "OfferStatus":["Not Contacted","Texted","Responded","Negotiating","Offer Made","Countered","Under Contract","Assigned","Closed","Dead"],
 "ExitStrategy":["Assignment","Double Close"],
 "ContractStatus":["Open","In Inspection","Marketing to Buyers","Buyer Assigned","Clear to Close","Closed","Cancelled"],
 "YesNo":["Y","N"],
 "PropertyType":["SFR","Multi-family (2-4)","Multi-family (5+)","Condo/Townhome","Mobile Home","Land","Any"],
 "RehabLevel":["Light/Cosmetic","Medium","Heavy","Full Gut","Any"],
}
st["A6"]="DROPDOWN LISTS – add or edit items in the cream cells (keep each list in its own column, no gaps)"; st["A6"].font=Font(bold=True,color=NAVY)
for j,(name,items) in enumerate(lists.items()):
    col=chr(ord("A")+j); h=st[f"{col}7"]; h.value=name; h.fill=HDR; h.font=HF; h.border=BOX
    st.column_dimensions[col].width=max(20,len(name)+4)
    for i in range(30):
        c=st[f"{col}{8+i}"]; c.fill=PatternFill("solid",fgColor="FFF9E5"); c.border=BOX
        if i<len(items): c.value=items[i]
    wb.defined_names[name]=DefinedName(name,attr_text=f"Settings!${col}$8:${col}$37")
wb.defined_names["MAO_Pct"]=DefinedName("MAO_Pct",attr_text="Settings!$B$3")
st.column_dimensions["A"].width=26
st.freeze_panes="A8"

# ---------------- Leads & Offers ----------------
ws=wb.create_sheet("Leads & Offers",0)
cols=["Lead ID","Date Added","Property Address","City","State","Zip","Owner Name","Phone","Lead Source","Beds","Baths","Sq Ft","Year Built","Condition","Motivation (1-5)","Asking Price","ARV","Est. Repairs","Wholesale Fee","MAO","Offer Amount","Offer Date","Offer Status","Counter Amount","Last Contact Date","Next Follow-Up Date","Days Since Contact","Notes"]
widths=[11,12,28,14,7,8,20,15,18,6,6,8,8,13,11,13,13,13,13,13,13,12,16,13,13,13,10,50]
header(ws,cols,widths)
ex=[
 ["EX-001",d(-20),"123 Maple St","Columbus","OH","43205","John Smith","(614) 555-0101","Absentee",3,1.5,1350,1955,"Needs Work",4,120000,185000,35000,10000,None,80000,d(-10),"Countered",95000,d(-6),d(-1),None,"EXAMPLE – DELETE ME. Tired of tenants; wants quick close. Overdue follow-up demo (row highlighted)."],
 ["EX-002",d(-15),"456 Oak Ave","Columbus","OH","43206","Mary Johnson","(614) 555-0102","Probate",4,2,1800,1962,"Major Rehab",5,150000,240000,60000,12000,None,110000,d(-5),"Under Contract",None,d(-2),d(3),None,"EXAMPLE – DELETE ME. Heir out of state, texted back same day. Offer above MAO (flagged)."],
 ["EX-003",d(-90),"22 Walnut St","Dayton","OH","45410","Linda Park","(937) 555-0103","Tax Delinquent",3,1,1150,1950,"Fair",4,100000,160000,30000,12000,None,70000,d(-80),"Closed",None,d(-30),None,None,"EXAMPLE – DELETE ME. Closed deal demo (see Under Contract tab)."],
]
for r in range(2,N+2):
    ws[f"T{r}"]=f'=IF(Q{r}="","",Q{r}*MAO_Pct-R{r}-S{r})'
    ws[f"AA{r}"]=f'=IF(Y{r}="","",TODAY()-Y{r})'
    ws[f"T{r}"].fill=OUT; ws[f"AA{r}"].fill=OUT
put_examples(ws,ex,skip=(20,27))
for c in "BVYZ": fmt(ws,c,DATE)
for c in "PQRSTUX": fmt(ws,c,MONEY)
fmt(ws,"L","#,##0"); fmt(ws,"AA","0")
ws["T1"].comment=Comment("Auto: ARV × MAO % (Settings!B3) − Est. Repairs − Wholesale Fee","Tracker")
ws["AA1"].comment=Comment("Auto: days since Last Contact Date","Tracker")
ws["U1"].comment=Comment("Turns RED if the offer is above MAO","Tracker")
dv_list(ws,"=LeadSource",f"I2:I{N+1}"); dv_list(ws,"=Condition",f"N2:N{N+1}")
dv_list(ws,"=Motivation",f"O2:O{N+1}","1 = low, 5 = very motivated")
dv_list(ws,"=OfferStatus",f"W2:W{N+1}")
ws.freeze_panes="D2"; ws.auto_filter.ref=f"A1:AB{N+1}"
ws.conditional_formatting.add(f"A2:AB{N+1}",FormulaRule(formula=['AND(ISNUMBER($Z2),$Z2<TODAY(),$W2<>"Closed",$W2<>"Dead")'],fill=PatternFill("solid",fgColor="F8CBAD")))
ws.conditional_formatting.add(f"U2:U{N+1}",FormulaRule(formula=['AND(ISNUMBER($U2),ISNUMBER($T2),$U2>$T2)'],fill=PatternFill("solid",fgColor="C00000"),font=Font(bold=True,color="FFFFFF")))
ws.conditional_formatting.add(f"W2:W{N+1}",FormulaRule(formula=['OR($W2="Under Contract",$W2="Assigned",$W2="Closed")'],fill=PatternFill("solid",fgColor="C6EFCE"),font=Font(color="006100",bold=True)))
ws.conditional_formatting.add(f"W2:W{N+1}",FormulaRule(formula=['$W2="Dead"'],font=Font(color="808080",strike=True)))
ws.conditional_formatting.add(f"O2:O{N+1}",CellIsRule(operator="greaterThanOrEqual",formula=["4"],font=Font(bold=True,color="C00000")))

# ---------------- Under Contract ----------------
uc=wb.create_sheet("Under Contract",1)
cols=["Lead ID","Address","Contract Price","Contract Date","Earnest Money","Inspection Period End","Closing Date","Days to Inspection Deadline","Title Company","Assignment or Double Close","Buyer Assigned","Assignment Fee","Status"]
header(uc,cols,[11,30,14,13,13,14,13,13,26,16,22,14,18])
M=200
for r in range(2,M+2):
    uc[f"B{r}"]=f"=IF(A{r}=\"\",\"\",IFERROR(INDEX('Leads & Offers'!$C:$C,MATCH(A{r},'Leads & Offers'!$A:$A,0)),\"(Lead ID not found)\"))"
    uc[f"H{r}"]=f'=IF(OR(F{r}="",M{r}="Closed",M{r}="Cancelled"),"",F{r}-TODAY())'
    uc[f"B{r}"].fill=OUT; uc[f"H{r}"].fill=OUT
for c in "DFG": fmt(uc,c,DATE,2,M+1)
for c in "CEL": fmt(uc,c,MONEY,2,M+1)
fmt(uc,"H","0",2,M+1)
exu=[["EX-002",None,110000,d(-4),1000,d(2),d(25),None,"Example Title Co","Assignment","Mike Investor",15000,"Buyer Assigned"],
     ["EX-003",None,70000,d(-80),500,d(-70),d(-45),None,"Example Title Co","Double Close","Sarah Flips",12000,"Closed"]]
put_examples(uc,exu,skip=(2,8))
uc["B1"].comment=Comment("Auto-fills from Lead ID (Leads & Offers sheet)","Tracker")
uc["H1"].comment=Comment("Auto: Inspection Period End − today. Red when 3 days or less.","Tracker")
uc["O1"]="⚠ Yellow rows are EXAMPLES – delete them."; uc["O1"].font=Font(italic=True,bold=True,color="C00000")
dv_list(uc,"=ExitStrategy",f"J2:J{M+1}"); dv_list(uc,"=ContractStatus",f"M2:M{M+1}")
v=DataValidation(type="list",formula1="='Cash Buyers'!$A$2:$A$301",allow_blank=True,showErrorMessage=False); uc.add_data_validation(v); v.add(f"K2:K{M+1}")
uc.freeze_panes="C2"; uc.auto_filter.ref=f"A1:M{M+1}"
uc.conditional_formatting.add(f"H2:H{M+1}",FormulaRule(formula=['AND(ISNUMBER($H2),$H2<=3)'],fill=PatternFill("solid",fgColor="C00000"),font=Font(bold=True,color="FFFFFF"),stopIfTrue=True))
uc.conditional_formatting.add(f"H2:H{M+1}",FormulaRule(formula=['AND(ISNUMBER($H2),$H2<=7)'],fill=PatternFill("solid",fgColor="FFEB9C")))
uc.conditional_formatting.add(f"M2:M{M+1}",FormulaRule(formula=['$M2="Closed"'],fill=PatternFill("solid",fgColor="C6EFCE"),font=Font(color="006100",bold=True)))

# ---------------- Cash Buyers ----------------
cb=wb.create_sheet("Cash Buyers",2)
cols=["Name","Company/LLC","Phone","Email","Target Areas","Property Types","Price Range","Rehab Level","Proof of Funds (Y/N)","Last Purchase","Deals Done With Me","Notes"]
header(cb,cols,[20,24,15,26,24,18,18,15,11,13,10,45])
exb=[["Mike Investor","MI Holdings LLC","(614) 555-0201","mike@example.com","Columbus 43205, 43206","SFR","$80k–$150k","Heavy","Y",d(-30),1,"EXAMPLE – DELETE ME. Closes in 10 days, prefers text."],
     ["Sarah Flips","Flip Right LLC","(937) 555-0202","sarah@example.com","Dayton, Kettering","SFR","$60k–$120k","Medium","Y",d(-45),1,"EXAMPLE – DELETE ME."]]
put_examples(cb,exb)
fmt(cb,"J",DATE,2,301)
dv_list(cb,"=PropertyType","F2:F301"); dv_list(cb,"=RehabLevel","H2:H301"); dv_list(cb,"=YesNo","I2:I301")
cb.freeze_panes="B2"; cb.auto_filter.ref="A1:L301"
cb.conditional_formatting.add("I2:I301",CellIsRule(operator="equal",formula=['"Y"'],fill=PatternFill("solid",fgColor="C6EFCE"),font=Font(color="006100",bold=True)))
cb.conditional_formatting.add("I2:I301",CellIsRule(operator="equal",formula=['"N"'],fill=PatternFill("solid",fgColor="FFC7CE"),font=Font(color="9C0006")))

# ---------------- Deal Analyzer ----------------
da=wb.create_sheet("Deal Analyzer",3)
for c,w in zip("ABCDEFG",[38,16,14,14,14,4,50]): da.column_dimensions[c].width=w
da["A1"]="DEAL ANALYZER – one-deal calculator"; da["A1"].font=Font(bold=True,size=14,color=NAVY)
da["A2"]="Green = your inputs. Blue = calculated. Numbers shown are EXAMPLES – overwrite them."; da["A2"].font=Font(italic=True,color="7F7F7F")
def lab(cell,text,bold=False): da[cell]=text; da[cell].font=Font(bold=bold)
def inp(cell,val,f=MONEY): da[cell]=val; da[cell].fill=INPUT; da[cell].border=BOX; da[cell].number_format=f
def out(cell,val,f=MONEY,big=False): da[cell]=val; da[cell].fill=OUT; da[cell].border=BOX; da[cell].number_format=f; da[cell].font=Font(bold=True,size=12 if big else 11)
da["A4"]="INPUTS"; da["A4"].font=Font(bold=True,color=NAVY,size=12)
lab("A5","Property Address"); inp("B5","123 Maple St (EXAMPLE)","@"); da.merge_cells("B5:E5")
lab("A6","Subject Sq Ft"); inp("B6",1350,"#,##0")
lab("A7","ARV override (leave blank to use comps)"); inp("B7",None)
lab("A8","Est. Repairs"); inp("B8",35000)
lab("A9","Wholesale Fee"); inp("B9",10000)
lab("A10","% Rule"); inp("B10",0.70,PCT); da["G10"]="Settings default is 70%; change here for this deal only."
da["A12"]="RESULTS"; da["A12"].font=Font(bold=True,color=NAVY,size=12)
lab("A13","ARV from comps (avg $/sqft × subject sq ft)"); out("B13",'=IFERROR(D29*B6,0)')
lab("A14","ARV used",True); out("B14",'=IF(ISNUMBER(B7),B7,B13)')
lab("A15","MAO = ARV × % − Repairs − Fee",True); out("B15",'=B14*B10-B8-B9',big=True)
lab("A17","OFFER SUGGESTIONS",True); lab("B17","% of MAO",True); lab("C17","Offer",True)
for r,(name,p) in zip((18,19,20),[("Low (opening offer)",0.85),("Mid (target)",0.925),("High (walk-away = MAO)",1.0)]):
    lab(f"A{r}",name); inp(f"B{r}",p,'0.0%'); out(f"C{r}",f'=MAX(0,ROUND(B15*B{r}/500,0)*500)')
da["G18"]="Offers rounded to nearest $500. Don't go above High."
da["A22"]="COMPARABLE SALES (3–5 comps)"; da["A22"].font=Font(bold=True,color=NAVY,size=12)
for c,t in zip("ABCDE",["Comp Address","Sold Price","Sq Ft","$/Sq Ft","Sold Date"]):
    x=da[f"{c}23"]; x.value=t; x.fill=HDR; x.font=HF; x.border=BOX; x.alignment=Alignment(horizontal="center")
comps=[("101 Elm St (EXAMPLE)",182000,1300,d(-40)),("55 Birch Ln (EXAMPLE)",195000,1420,d(-75)),("9 Cedar Ct (EXAMPLE)",176000,1280,d(-100)),(None,)*4,(None,)*4]
for i,(a,p,sf,dd) in enumerate(comps):
    r=24+i
    inp(f"A{r}",a,"@"); inp(f"B{r}",p); inp(f"C{r}",sf,"#,##0"); inp(f"E{r}",dd,DATE)
    out(f"D{r}",f'=IF(AND(ISNUMBER(B{r}),ISNUMBER(C{r})),IF(C{r}>0,B{r}/C{r},""),"")','$#,##0.00'); da[f"D{r}"].font=Font()
lab("C29","Avg $/Sq Ft",True); out("D29",'=IFERROR(AVERAGE(D24:D28),0)','$#,##0.00')
lab("C30","Number of Comps"); out("D30",'=COUNT(D24:D28)','0')
da["G24"]="Avg $/sqft × Subject Sq Ft feeds 'ARV from comps' above."
da.freeze_panes="A4"; da.sheet_view.showGridLines=False

# ---------------- Dashboard ----------------
db=wb.create_sheet("Dashboard",0)
db.column_dimensions["A"].width=36; db.column_dimensions["B"].width=16; db.column_dimensions["C"].width=4
db.column_dimensions["D"].width=22; db.column_dimensions["E"].width=10
db["A1"]="WHOLESALING DASHBOARD – Ariella Yavno"; db["A1"].font=Font(bold=True,size=16,color=NAVY)
db["A2"]='="As of "&TEXT(TODAY(),"mmm d, yyyy")&"  •  Example rows (EX-…) are counted until you delete them"'; db["A2"].font=Font(italic=True,color="7F7F7F")
L="'Leads & Offers'"; U="'Under Contract'"
kpis=[("Total Leads",f"=COUNTA({L}!A2:A{N+1})","0"),
("Offers Made (offer amount entered)",f"=COUNT({L}!U2:U{N+1})","0"),
("Offers Above MAO",f'=SUMPRODUCT(ISNUMBER({L}!U2:U{N+1})*ISNUMBER({L}!T2:T{N+1})*({L}!U2:U{N+1}>{L}!T2:T{N+1}))',"0"),
("Follow-Ups Overdue",f'=SUMPRODUCT(ISNUMBER({L}!Z2:Z{N+1})*({L}!Z2:Z{N+1}<TODAY())*({L}!W2:W{N+1}<>"Closed")*({L}!W2:W{N+1}<>"Dead"))',"0"),
("Deals Under Contract (active)",f'=COUNTA({U}!A2:A{M+1})-COUNTIF({U}!M2:M{M+1},"Closed")-COUNTIF({U}!M2:M{M+1},"Cancelled")',"0"),
("Deals Closed",f'=COUNTIF({U}!M2:M{M+1},"Closed")',"0"),
("Total Assignment Fees (closed)",f'=SUMIF({U}!M2:M{M+1},"Closed",{U}!L2:L{M+1})',MONEY),
("Average Fee (closed)",f'=IFERROR(AVERAGEIF({U}!M2:M{M+1},"Closed",{U}!L2:L{M+1}),0)',MONEY),
("Pipeline Fees (active contracts)",f'=SUM({U}!L2:L{M+1})-SUMIF({U}!M2:M{M+1},"Closed",{U}!L2:L{M+1})-SUMIF({U}!M2:M{M+1},"Cancelled",{U}!L2:L{M+1})',MONEY),
("Lead → Contract Rate",'=IFERROR((B8+B9)/B4,0)','0.0%')]
db["A3"]="KEY METRICS"; db["A3"].font=Font(bold=True,color=NAVY,size=12)
for i,(name,f,nf) in enumerate(kpis):
    r=4+i; db[f"A{r}"]=name; db[f"B{r}"]=f; db[f"B{r}"].number_format=nf
    db[f"A{r}"].border=BOX; db[f"B{r}"].border=BOX; db[f"B{r}"].fill=OUT; db[f"B{r}"].font=Font(bold=True,size=12)
db.conditional_formatting.add("B6:B7",CellIsRule(operator="greaterThan",formula=["0"],font=Font(bold=True,color="C00000")))
def table(r0,title,items,col):
    db[f"D{r0}"]=title; db[f"D{r0}"].font=Font(bold=True,color=NAVY,size=12)
    db[f"D{r0+1}"]=title.split()[-1].title(); db[f"E{r0+1}"]="Count"
    for c in (f"D{r0+1}",f"E{r0+1}"): db[c].fill=HDR; db[c].font=HF; db[c].border=BOX
    for i,s in enumerate(items):
        r=r0+2+i; db[f"D{r}"]=s; db[f"E{r}"]=f'=COUNTIF({L}!{col}$2:{col}${N+1},D{r})'
        db[f"D{r}"].border=BOX; db[f"E{r}"].border=BOX
table(3,"LEADS BY STATUS",lists["OfferStatus"],"W")
table(16,"LEADS BY SOURCE",lists["LeadSource"],"I")
ch=BarChart(); ch.type="bar"; ch.title="Leads by Status"; ch.legend=None; ch.style=10
ch.add_data(Reference(db,min_col=5,min_row=4,max_row=14),titles_from_data=True)
ch.set_categories(Reference(db,min_col=4,min_row=5,max_row=14)); ch.height=8; ch.width=14
db.add_chart(ch,"G3")
db.sheet_view.showGridLines=False

tabs={"Dashboard":"1F3864","Leads & Offers":"2E75B6","Under Contract":"70AD47","Cash Buyers":"ED7D31","Deal Analyzer":"7030A0","Settings":"7F7F7F"}
for s in wb.worksheets: s.sheet_properties.tabColor=tabs[s.title]
wb.active=1
wb.calculation.fullCalcOnLoad=True
wb.save(OUTFILE); print("saved",OUTFILE)
