import json,math,sys,numpy as np, itertools
d=json.load(open(sys.argv[1]))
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
    segs=[math.dist(p[i],p[i+1]) for i in range(len(p)-1)]; tot=sum(segs); want=tot*(t-cur['t0'])/(cur['t1']-cur['t0']); acc=0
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
veh=[e for e in d['entities'] if e['kind'] in('bus','truck')]
band=lambda e:e.get('band',e['name'])
res={}
dt=float(sys.argv[2]) if len(sys.argv)>2 else 1/30
for t in np.arange(0,760,dt):
    st=[]
    for e in veh:
        p=pos(e,t)
        if p: k='bus' if e['kind']=='bus' else e['vkind']; L,W=VEH[k]; st.append((e,p,rect(p[0],p[1],p[2],L,W)))
    for (e1,p1,r1),(e2,p2,r2) in itertools.combinations(st,2):
        if math.dist(p1[:2],p2[:2])>60: continue
        if not sat(r1,r2): continue
        same=band(e1)==band(e2)
        typ=('PARKED-PARKED' if not p1[3] and not p2[3] else 'MOVING-PARKED' if (p1[3]!=p2[3]) else 'MOVING-MOVING')+(' same-band' if same else '')
        key=(typ,e1['name'],e2['name'])
        if key not in res: res[key]=[t,t,(round(p1[0]),round(p1[1]))]
        res[key][1]=t
fm=lambda t:f"{10+int(t//60)%12 if 10+int(t//60)!=12 else 12}:{int(t%60):02d}"
def fm(t):
    h=10+int(t//60); m=int(t%60); return f"{h if h<=12 else h-12}:{m:02d}"
for k,v in sorted(res.items(),key=lambda kv:(kv[0][0],kv[1][0])):
    print(k[0],'|',k[1],'x',k[2],'|',fm(v[0]),'-',fm(v[1]),'@',v[2])
