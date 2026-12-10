# Lot C check: trucks through occupied bays, trucks near other bands, trucks near moving buses, tightest turn per truck.
# usage: python3 lotc_compare.py out/<plan>.json
import json, math, sys
sys.argv=[sys.argv[0], sys.argv[1]]; exec(open('audit2.py').read().split("over={}")[0])
from shapely.geometry import Polygon, Point
fm=lambda t:f"{(10+int(t//60)-1)%12+1}:{int(t%60):02d}"
inC=lambda x,y: 1255<=x<=1450 and -235<=y<=200
bays={b['name'].split(' ',1)[1]:Polygon(b['pts']) for b in d['static']['bays'] if b.get('style')=='truck' and b['name'][:1]=='C' and b['name'][1:2].isdigit()}
tr=[e for e in veh if e['kind']=='truck' and band(e) in bays]
occ={nm:(min(e['legs'][0]['t1'] for e in tr if band(e)==nm), max(e['legs'][-1]['t0'] for e in tr if band(e)==nm)) for nm in bays}
res={'thru_bay':[], 'band_close':[], 'bus_close':[], 'radius':{}}
for e in tr:   # sharpest turn on the way in and out (3-point circle radius over points >= 8 ft apart, inside Lot C)
    for li,g in enumerate(e['legs']):
        p=[q for q in g['pts'] if inC(*q)]; r=1e9
        for a,b,c in zip(p,p[1:],p[2:]):
            A,B,C=math.dist(b,c),math.dist(a,c),math.dist(a,b)
            if min(A,C)<8: continue
            s=(A+B+C)/2; ar=max(1e-9,(s*(s-A)*(s-B)*(s-C)))**.5; r=min(r,A*B*C/(4*ar))
        res['radius'][(e['name'],('in','out')[min(li,1)])]=r
seen=set()
for i in range(0,int(780*30)):
    t=i/30
    for e in tr:
        q=pos(e,t)
        if not q or not q[3] or not inC(q[0],q[1]): continue
        x,y,h,_=q; L,W=VEH[e.get('vkind','box')]; R=rect(x,y,h,L,W); poly=Polygon(R)
        for nm,P in bays.items():   # driving through another band's bay while it is occupied
            if nm!=band(e) and occ[nm][0]<=t<=occ[nm][1] and poly.intersection(P).area>15 and (e['name'],nm) not in seen:
                seen.add((e['name'],nm)); res['thru_bay'].append((fm(t),e['name'],nm))
        for b in bands:
            if band(b)==band(e): continue
            p=pos(b,t)
            if p and segdist((p[0],p[1]),R)<15 and (e['name'],band(b),int(t//5)) not in seen:
                seen.add((e['name'],band(b),int(t//5))); res['band_close'].append((fm(t),e['name'],band(b)))
        for o in veh:
            if o is e or o['kind']!='bus': continue
            p=pos(o,t)
            if p and p[3] and inC(p[0],p[1]) and math.dist((x,y),(p[0],p[1]))<35 and (e['name'],o['name'],int(t//5)) not in seen:
                seen.add((e['name'],o['name'],int(t//5))); res['bus_close'].append((fm(t),e['name'],o['name']))
print(sys.argv[1].split('/')[-1])
print('  Lot C trucks driving through another band\'s occupied bay:', len(res['thru_bay']), res['thru_bay'][:8])
print('  moving Lot C truck within 15 ft of another band\'s students:', len(res['band_close']), res['band_close'][:8])
print('  moving Lot C truck within 35 ft of a moving bus in Lot C:', len(res['bus_close']), res['bus_close'][:10])
print('  tightest turn per truck (ft radius, in / out):')
for nm in sorted({k[0] for k in res['radius']}): print(f"    {nm:<24} in {res['radius'].get((nm,'in'),0):6.0f}  out {res['radius'].get((nm,'out'),0):6.0f}")
