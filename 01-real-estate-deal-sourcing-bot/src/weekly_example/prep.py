import json,re
L=json.load(open('../new_listings.json'))
skip={'90000023','90000024','90000022'}
out=[]
for l in L:
    if str(l['zpid']) in skip: continue
    b=l['beds']
    m=re.match(r'\s*(\d+)\s*(?:bd)?\s*/\s*(\d+)\s*(?:ba)?\s*/\s*([\d,]+)',b)
    beds,baths,sqft=(int(m.group(1)),int(m.group(2)),int(m.group(3).replace(',',''))) if m else (None,None,None)
    street=l['address'].split(',')[0]
    slug=re.sub(r'[^A-Za-z0-9]+','-',l['address'].replace(',',' ')).strip('-')
    parts=[p.strip() for p in l['address'].split(',')]
    if len(parts)==2:  # "123 Example St, 33803"
        city={'Lakeland':'Lakeland','Jacksonville':'Jacksonville','Orlando':'Orlando','Ocala':'Ocala'}.get(l['city'],l['city'])
        addr=f"{parts[0]}, {city}, FL {parts[1]}"
    else: addr=l['address']
    slug=re.sub(r'[^A-Za-z0-9]+','-',addr.replace(',',' ')).strip('-')
    out.append(dict(city=l['city'].lower().replace(' ','_'),zpid=str(l['zpid']),address=addr,price=l['price'],beds=beds,baths=baths,sqft=sqft,type='',
        days=l['days'],badge=l['badge'],url=f"https://www.zillow.com/homedetails/{slug}/{l['zpid']}_zpid/"))
json.dump(out,open('listings_12.json','w'),indent=1)
for o in out: print(o)
