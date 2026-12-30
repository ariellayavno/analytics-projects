import json,requests,urllib.parse,re
L=json.load(open('../zillow_fsbo_tampa.json'))['results']
out={}
for x in L:
    m=re.match(r'(.*?),\s*(\d{5})',x['address']); a=m.group(1); z=m.group(2)
    a2=re.split(r' (?:#|APT|UNIT)',a)[0]
    q=urllib.parse.quote(f"{a2}, Tampa, FL {z}")
    try:
        r=requests.get(f"https://geocoding.geo.census.gov/geocoder/locations/onelineaddress?address={q}&benchmark=Public_AR_Current&format=json",timeout=30).json()
        am=r['result']['addressMatches']
        out[x['zpid']]=am[0]['coordinates'] if am else None
    except Exception as e: out[x['zpid']]=None
    print(x['zpid'],a,out[x['zpid']])
json.dump(out,open('geo.json','w'))
