"""Checks the generated timeline: no two parked vehicles on top of each other, no moving vehicle passing through a parked one
(other bands), nothing stopped in the truck lane, bus-lot peak, last vehicle off campus. Exit code 1 on any failure."""
import json, itertools, sys, numpy as np
d=json.load(open('out/anim.json')); F=json.load(open('data/kml.json'))
def pos(e,t):
    L=e['legs']; cur=None
    for g in L:
        if t>=g['t0']: cur=g
    if cur is None or t>L[-1]['t1']: return None
    if t>=cur['t1']: return (cur['pts'][-1],False)
    p=cur['pts']; segs=[((p[i+1][0]-p[i][0])**2+(p[i+1][1]-p[i][1])**2)**.5 for i in range(len(p)-1)]; tot=sum(segs); want=tot*(t-cur['t0'])/(cur['t1']-cur['t0']); acc=0
    for i,sg in enumerate(segs):
        if acc+sg>=want or i==len(segs)-1:
            f=(want-acc)/sg if sg else 0; return ((p[i][0]+(p[i+1][0]-p[i][0])*f,p[i][1]+(p[i+1][1]-p[i][1])*f),True)
        acc+=sg
def inside(poly,pt):
    x,y=pt; n=len(poly); ins=False; j=n-1
    for i in range(n):
        xi,yi=poly[i]; xj,yj=poly[j]
        if (yi>y)!=(yj>y) and x<(xj-xi)*(y-yi)/(yj-yi)+xi: ins=not ins
        j=i
    return ins
veh=[e for e in d['entities'] if e['kind'] in('bus','truck')]
key=lambda n:n.split(' bus')[0].split(' semi')[0].split(' box')[0].split(' trailer')[0]
worst=set(); hits=set(); lane=set(); peak=0
for t in np.arange(0,760,0.5):
    st=[(e['name'],pos(e,t)) for e in veh]; st=[(n,p) for n,p in st if p]
    prk=[(n,p[0]) for n,p in st if not p[1]]; mov=[(n,p[0]) for n,p in st if p[1]]
    peak=max(peak,sum(1 for n,p in prk if p[1]<-1200 and 'bus' in n))
    for n,p in prk:
        if inside(F['Main Lane for Trucks'],p): lane.add(n)
    for (na,a),(nb,b) in itertools.combinations(prk,2):
        if ((a[0]-b[0])**2+(a[1]-b[1])**2)**.5<9: worst.add((na,nb))
    for n1,a in mov:
        for n2,b in prk:
            if key(n1)!=key(n2) and ((a[0]-b[0])**2+(a[1]-b[1])**2)**.5<7: hits.add((n1,n2))
last=max(e['legs'][-1]['t1'] for e in veh)
print('parked overlaps:',sorted(worst)); print('drive-throughs:',sorted(hits)); print('stopped in truck lane:',sorted(lane))
print('bus lot peak:',peak,'/ 38'); print('last vehicle off campus:',f'{10+int(last//60)}:{int(last%60):02d}')
sys.exit(1 if (worst or hits or lane) else 0)
