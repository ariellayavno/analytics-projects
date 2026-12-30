import re
SUF={'STREET':'ST','AVENUE':'AVE','AV':'AVE','DRIVE':'DR','COURT':'CT','LANE':'LN','TERRACE':'TER','TERR':'TER','PLACE':'PL','CIRCLE':'CIR','BOULEVARD':'BLVD','ROAD':'RD',
 'WAY':'WAY','PARKWAY':'PKWY','HIGHWAY':'HWY','TRAIL':'TRL','LOOP':'LOOP','RUN':'RUN','PATH':'PATH','POINT':'PT','PASS':'PASS','ROW':'ROW','SQUARE':'SQ','COVE':'CV',
 'CRESCENT':'CRES','EXTENSION':'EXT','ALLEY':'ALY','BEND':'BND','CROSSING':'XING','GLEN':'GLN','HILL':'HL','HOLLOW':'HOLW','LANDING':'LNDG','MANOR':'MNR','PARK':'PARK',
 'PIKE':'PIKE','PLAZA':'PLZ','RIDGE':'RDG','SPRINGS':'SPGS','VIEW':'VW','VISTA':'VIS','WALK':'WALK','TRACE':'TRCE','CIRCUIT':'CIR','PT':'PT','CRK':'CRK','CREEK':'CRK','HWY':'HWY','CSWY':'CSWY','CAUSEWAY':'CSWY','TR':'TRL','PKY':'PKWY'}
SUFS=set(SUF.values())|{'ST','AVE','DR','CT','LN','TER','PL','CIR','BLVD','RD','WAY','PKWY','HWY','TRL'}
DIR={'NORTH':'N','SOUTH':'S','EAST':'E','WEST':'W','NORTHEAST':'NE','NORTHWEST':'NW','SOUTHEAST':'SE','SOUTHWEST':'SW'}
DIRS={'N','S','E','W','NE','NW','SE','SW'}
def norm(a):
    a=(a or '').upper()
    a=re.sub(r'\s+(APT|UNIT|STE|#|LOT|BLDG)\s*.*$','',a)
    a=a.replace('#',' ')
    a=re.sub(r'[^A-Z0-9 ]',' ',a)
    t=[DIR.get(x,x) for x in a.split()]
    t=[SUF.get(x,x) for x in t]
    return t
def key(a):
    t=norm(a)
    if not t: return ('','')
    num=t[0]; rest=t[1:]
    core=[x for x in rest if x not in DIRS and x not in SUFS]
    if not core: core=rest
    return (num,' '.join(core))
def unit(a):
    m=re.search(r'\s(APT|UNIT|STE|#|LOT|BLDG)\s*(\S+)',(a or '').upper())
    return m.group(2) if m else ''
def keyd(a):
    t=norm(a)
    if not t: return ('','')
    num=t[0]; rest=t[1:]
    core=[x for x in rest if x not in SUFS]
    if not core: core=rest
    return (num,' '.join(core))
