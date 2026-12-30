"""Pull recent LLC/entity buyers from the free Hillsborough County Property Appraiser 'allsales' file.
Run: python3 pull_hillsborough_buyers.py   (needs: pip install requests pandas dbfread)
Source: https://downloads.hcpafl.org/  (public, no login). Output: recent_llc_buyers.csv
"""
import re, os, zipfile, datetime as dt, requests, pandas as pd
from dbfread import DBF
URL='https://downloads.hcpafl.org/'
if not os.path.exists('allsales.dbf'):
    s=requests.Session(); s.headers['User-Agent']='Mozilla/5.0'
    h=s.get(URL,timeout=30).text
    # find the postback target for the allsales zip row
    m=re.search(r"__doPostBack\(&#39;([^&]+)&#39;,&#39;&#39;\)\"><i[^>]*></i>\s*allsales",h)
    d={n.group(1):(v.group(1) if v else '') for x in re.finditer(r'<input[^>]*type="hidden"[^>]*>',h)
       for n in [re.search(r'name="([^"]*)"',x.group(0))] for v in [re.search(r'value="([^"]*)"',x.group(0))] if n}
    d['__EVENTTARGET']=m.group(1); d['__EVENTARGUMENT']=''
    open('allsales.zip','wb').write(s.post(URL,data=d,timeout=600).content)
    zipfile.ZipFile('allsales.zip').extract('allsales.dbf')
cut=dt.date.today()-dt.timedelta(days=270)
rows=[dict(r) for r in DBF('allsales.dbf',encoding='latin-1',lowernames=True) if r['s_date'] and r['s_date']>=cut]
df=pd.DataFrame(rows)
ent=r'\b(?:LLC|INC|CORP|LP|LTD|HOLDINGS|PROPERTIES|INVESTMENTS?|CAPITAL|VENTURES|BUYERS|EQUITY|ACQUISITIONS?)\b'
bld='LENNAR|PULTE|DEVELOPMENT|HORTON|NVR|ASHTON|WEEKLEY|TOLL|CARDEL|RICHMOND|MOBLEY|RYAN|MARONDA|CLAYTON|WEST BAY|STRADA|TRUSTEE'
x=df[(df.s_type.isin(['WD','FD']))&(df.qu=='Q')&(df.vi=='I')&(df.s_amt.between(60000,600000))
     &df.grantee.fillna('').str.contains(ent,case=False,regex=True)&~df.grantee.fillna('').str.contains(bld,case=False,regex=True)]
g=x.groupby('grantee').agg(purchases=('folio','count'),avg_price=('s_amt','mean'),last_sale=('s_date','max')).sort_values('purchases',ascending=False)
g.to_csv('recent_llc_buyers.csv'); print(g.head(30))
