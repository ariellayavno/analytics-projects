import csv
H=["Name","Type","Website","Public Phone","Public Email","Areas/Focus","Source URL","Notes"]
R=[]
def a(*r): R.append(list(r))
W="Wholesaler-friendly buyer (accepts deal submissions)"
L="Local 'we buy houses' investor"
# Public portfolio copy: original buyer records replaced with synthetic examples.
a("Example Buyer One", W, "https://example.com/buyer-one", "(202) 555-0101", "buyer1@example.com", "Tampa Bay", "https://example.com", "Synthetic example")
a("Example Buyer Two", L, "https://example.com/buyer-two", "(202) 555-0102", "buyer2@example.com", "Hillsborough County", "https://example.com", "Synthetic example")

rec="Public-record repeat buyer (no public contact found)"
src="https://downloads.hcpafl.org/"
for n,c,note in [("EXAMPLE PROPERTY BUYERS LLC","4","Synthetic example")]:
    a(n.title().replace("Llc","LLC"),rec,"","","","Hillsborough County: %s qualified entity purchases Mar-Sep 2026 in filtered sample. %s"%(c,note),src,"From HCPA allsales file (buyer = grantee; cash vs financed NOT verified). To find contact: look up the LLC on Sunbiz (search.sunbiz.org) for registered agent/manager, then check the clerk deed. Details in Hillsborough_LLC_Buyers_Sample.csv.")
with open('Tampa_Cash_Buyers.csv','w',newline='',encoding='utf-8') as f:
    w=csv.writer(f); w.writerow(H); w.writerows(R)
print(len(R))
