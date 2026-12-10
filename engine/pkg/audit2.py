"""Stricter audit for any out/anim*.json: real vehicle footprints sampled every 2 s, plus where moving vehicles pass close to walking bands.
usage: python audit2.py out/anim_south.json [--quiet]
Reports (1) vehicle overlaps off the public roads (parked-parked, moving-through-parked, moving-moving), other bands only;
(2) student/vehicle close passes: a moving truck or bus within 12 ft of a band group's edge, by place and time;
(3) bus-lot peak. Exit code 1 if (1) finds anything."""
import json, math, sys, itertools
import numpy as np
d=json.load(open(sys.argv[1])); quiet='--quiet' in sys.argv
VEH={'semi':(72,8.5),'box':(26,8),'trailer':(44,7),'bus':(40,10)}
def pos(e,t):
    L=e['legs']
    if t<L[0]['t0'] or t>L[-1]['t1']+0.01: return None
    cur=None
    for g in L:
        if t>=g['t0']: cur=g
        else: break
    p=cur['pts']; rev=math.pi if cur.get('rev') else 0
    if t>=cur['t1']:
        a=p[-2] if len(p)>1 else p[-1]; b=p[-1]
        h=math.radians(e['ang']) if ('ang' in e and cur is L[0]) else math.atan2(b[1]-a[1],b[0]-a[0])+rev
        return b[0],b[1],h,False
    segs=[math.dist(p[i],p[i+1]) for i in range(len(p)-1)]; tot=sum(segs) or 1e-9; want=tot*(t-cur['t0'])/(cur['t1']-cur['t0']); acc=0
    for i,s in enumerate(segs):
        if acc+s>=want or i==len(segs)-1:
            f=(want-acc)/s if s else 0; a,b=p[i],p[i+1]
            return a[0]+(b[0]-a[0])*f,a[1]+(b[1]-a[1])*f,math.atan2(b[1]-a[1],b[0]-a[0])+rev,True
        acc+=s
def rect(x,y,h,L,W):
    c,s=math.cos(h),math.sin(h); ux,uy=c*L/2,s*L/2; vx,vy=-s*W/2,c*W/2
    return [(x+ux+vx,y+uy+vy),(x+ux-vx,y+uy-vy),(x-ux-vx,y-uy-vy),(x-ux+vx,y-uy+vy)]
def sat(A,B):
    for P in (A,B):
        for i in range(4):
            ex,ey=P[(i+1)%4][0]-P[i][0],P[(i+1)%4][1]-P[i][1]; nx,ny=-ey,ex
            pa=[q[0]*nx+q[1]*ny for q in A]; pb=[q[0]*nx+q[1]*ny for q in B]
            if max(pa)<=min(pb) or max(pb)<=min(pa): return False
    return True
def segdist(p,A):   # distance from point to rectangle (0 inside)
    best=1e9
    for i in range(4):
        a=A[i]; b=A[(i+1)%4]; dx,dy=b[0]-a[0],b[1]-a[1]; L2=dx*dx+dy*dy
        t=max(0,min(1,((p[0]-a[0])*dx+(p[1]-a[1])*dy)/L2)); best=min(best,math.dist(p,(a[0]+t*dx,a[1]+t*dy)))
    return 0 if sat(A,[(p[0]-.01,p[1]-.01),(p[0]+.01,p[1]-.01),(p[0]+.01,p[1]+.01),(p[0]-.01,p[1]+.01)]) else best
GEB=[(1566,404),(1564,364),(1559,297),(1547,168),(1521,-181),(1500,-462),(1484,-685),(1470,-870),(1448,-1180),(1438,-1321)]
def _dseg(p,a,b):
    dx,dy=b[0]-a[0],b[1]-a[1]; t=max(0,min(1,((p[0]-a[0])*dx+(p[1]-a[1])*dy)/(dx*dx+dy*dy))); return math.dist(p,(a[0]+t*dx,a[1]+t*dy))
def on_road(x,y):   # Belvo, Gebhart, inside the bus lot (bays are assigned separately)
    return y>372 or y<-1235 or min(_dseg((x,y),a,b) for a,b in zip(GEB,GEB[1:]))<25
PLACES=[('Gate B drive / sign',lambda x,y:380<=x<=470 and 60<=y<=372),('Exit Only row (bus drop)',lambda x,y:470<x<=800 and 60<y<=372),
        ('drive by Lanes 5/6 (south of sign)',lambda x,y:480<=x<=620 and -240<=y<60),('truck rows / aisles',lambda x,y:60<=x<480 and -175<=y<60),
        ('Lot A / Lot B (north lot)',lambda x,y:x<480 and y>=60),('lane behind school',lambda x,y:620<x<=1480 and -260<=y<=-120),
        ('Lot C / entrance road',lambda x,y:1150<=x<=1480 and -200<y<=372),('field / stands area',lambda x,y:y<-240)]
def place(x,y):
    for n,f in PLACES:
        if f(x,y): return n
    return 'other'
veh=[e for e in d['entities'] if e['kind'] in('bus','truck')]; bands=[e for e in d['entities'] if e['kind']=='band']
band=lambda e:e.get('band',e['name'])
over={}; close={}; peak=(0,0)
fm=lambda t:f"{(10+int(t//60)-1)%12+1}:{int(t%60):02d}"
for t in np.arange(0,760,1/30):
    st=[]
    for e in veh:
        p=pos(e,t)
        if p: k='bus' if e['kind']=='bus' else e['vkind']; L,W=VEH[k]; st.append((e,p,rect(p[0],p[1],p[2],L,W)))
    n=sum(1 for e,p,r in st if e['kind']=='bus' and not p[3] and p[1]<-1200);
    if n>peak[0]: peak=(n,t)
    for (e1,p1,r1),(e2,p2,r2) in itertools.combinations(st,2):
        if band(e1)==band(e2) or math.dist(p1[:2],p2[:2])>60: continue
        if on_road(p1[0],p1[1]) and on_road(p2[0],p2[1]): continue
        if not sat(r1,r2): continue
        typ='PARKED-PARKED' if not p1[3] and not p2[3] else 'MOVING-PARKED' if p1[3]!=p2[3] else 'MOVING-MOVING'
        k=(typ,e1['name'],e2['name']); over.setdefault(k,[t,t,(round(p1[0]),round(p1[1]))]); over[k][1]=t
    if int(t*30)%3: continue   # band proximity every 6 s
    for b in bands:
        pb=pos(b,t)
        if not pb or not pb[3]: continue
        rb=math.sqrt(b.get('students',100))*0.9
        for e,p,r in st:
            if not p[3] or on_road(p[0],p[1]) or e.get('band')==b['name']: continue   # a band's own buses/trucks excluded
            if math.dist(pb[:2],p[:2])>80: continue
            if segdist(pb[:2],r)<rb+12:
                k=(b['name'],e['name']); close.setdefault(k,[t,t,place(pb[0],pb[1])]); close[k][1]=t
print(f"== {d['static'].get('scenario','North Lot Plan (gen.py)')}: {sys.argv[1]}")
print('vehicle overlaps off public roads (other bands):',len(over))
for k,v in sorted(over.items(),key=lambda kv:kv[1][0]): print(f"   {k[0]:14s} {k[1]} x {k[2]}  {fm(v[0])}-{fm(v[1])} @ {v[2]}")
byplace={}
for (b,v),(t0,t1,pl) in close.items(): byplace.setdefault(pl,[]).append((t0,b,v))
print('student/vehicle close passes (moving vehicle within 12 ft of a walking band):',len(close))
for pl,L in sorted(byplace.items(),key=lambda kv:-len(kv[1])):
    print(f"   {pl}: {len(L)}")
    if not quiet:
        for t0,b,v in sorted(L)[:12]: print(f"        {fm(t0)}  {b} <-> {v}")
print('bus lot peak:',peak[0],'at',fm(peak[1]))
last=max(e['legs'][-1]['t1'] for e in veh); print('last vehicle off campus:',fm(last))
sys.exit(1 if over else 0)
