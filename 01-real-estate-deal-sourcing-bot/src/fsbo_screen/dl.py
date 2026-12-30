import re,sys,requests
URL='https://downloads.hcpafl.org/'
target,out=sys.argv[1],sys.argv[2]
s=requests.Session(); s.headers['User-Agent']='Mozilla/5.0'
h=s.get(URL,timeout=30).text
d={}
for x in re.finditer(r'<input[^>]*type="hidden"[^>]*>',h):
    n=re.search(r'name="([^"]*)"',x.group(0)); v=re.search(r'value="([^"]*)"',x.group(0))
    if n: d[n.group(1)]=v.group(1) if v else ''
d['__EVENTTARGET']=target; d['__EVENTARGUMENT']=''
r=s.post(URL,data=d,timeout=900,stream=True)
with open(out,'wb') as f:
    for c in r.iter_content(1<<20): f.write(c)
print(r.status_code,r.headers.get('content-type'))
