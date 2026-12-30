import requests,io,csv,sys,json
UA="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0 Safari/537.36"
def rf(lon,lat,d=0.012,days=365,uipt='1,2,3,4'):
    poly=f"{lon-d} {lat-d},{lon+d} {lat-d},{lon+d} {lat+d},{lon-d} {lat+d},{lon-d} {lat-d}"
    r=requests.get("https://www.redfin.com/stingray/api/gis-csv",params=dict(al=1,num_homes=350,poly=poly,sold_within_days=days,status=9,uipt=uipt,v=8),headers={'User-Agent':UA},timeout=60)
    return r.status_code,r.text
if __name__=='__main__':
    c,t=rf(-82.46,27.95)
    print(c,len(t)); print(t[:1500])
