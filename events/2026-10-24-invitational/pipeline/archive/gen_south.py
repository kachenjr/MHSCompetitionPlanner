"""SOUTH LOT PLAN scenario (see DECISIONS.md 'Concept under evaluation'). Writes out/anim_south.json in the same format as gen.py.
Lot A + north rows = spectators; trucks on Spectator Lines 1/2 (KML 'Lot B Lane 5' = Row 1 early bands, 'Lane 6' = Row 2 late bands);
Lot C sliced into 5 lanes; Lakota West's semis in the lane; ALL buses park in the bus lot;
Lot A/B-area bands' buses drop on the Exit Only row in front of Warm Up A/B and leave to Belvo."""
import json, math, numpy as np
import os
O=json.load(open('data/kml.json')); N=json.load(open(next(f for f in ('data/kml_v4.json','data/kml_v3.json','data/kml_v2.json') if os.path.exists(f))))
def T(h,m): return (h-10)*60+m
WALK=220; ROAD=1000; LOT=500; LANE10=880   # ft/min; LANE10 = 10 MPH behind the school
LEN={'semi':72,'box':26,'trailer':44}
# ---------------- band table (vehicles from data/transportation.csv) ----------------
bands=[ # name, cls, area, checkin, wu, wustart, perform, semis, boxes, trailers, buses
 ('National Trail','A','R1',T(10,55),'A',T(12,10),T(12,55),0,0,1,1),
 ('Grant County','A','R1',T(11,10),'B',T(12,25),T(13,10),0,1,1,2),
 ('Madison','A','C',T(11,25),'C',T(12,40),T(13,25),0,1,0,2),
 ('Alter','A','R1',T(11,40),'A',T(12,55),T(13,40),0,1,0,1),
 ('Grove City Christian','AA','R1',T(12,10),'B',T(13,25),T(14,10),0,1,0,2),
 ('Colerain','AA','C',T(12,25),'C',T(13,40),T(14,25),1,0,0,3),
 ('Franklin','AA','R1',T(12,40),'A',T(13,55),T(14,40),1,0,0,3),
 ('Butler','AA','R1',T(12,55),'B',T(14,10),T(14,55),0,1,1,2),
 ('West Carrollton','AA','C',T(13,10),'C',T(14,25),T(15,10),0,1,0,2),
 ('Taylor','AA','R1',T(13,25),'A',T(14,40),T(15,25),0,1,1,2),
 ('Mason County','AA','R1',T(13,40),'B',T(14,55),T(15,40),0,1,0,2),
 ('Brookville','AAA','C',T(15,40),'C',T(16,55),T(17,40),0,1,1,3),
 ('John Hardin','AAA','R2',T(15,55),'A',T(17,10),T(17,55),1,0,0,3),
 ('Waynesville','AAA','R2',T(16,10),'B',T(17,25),T(18,10),0,1,1,3),
 ('Carroll','AAA','C',T(16,25),'C',T(17,40),T(18,25),0,1,0,2),
 ('Piqua','AAAA','R2',T(16,55),'A',T(18,10),T(18,55),1,0,0,4),
 ('Fairborn','AAAA','R2',T(17,10),'B',T(18,25),T(19,10),1,0,0,4),
 ('Kings','AAAA','C',T(17,25),'C',T(18,40),T(19,25),1,0,0,4),
 ('Lebanon','AAAA','R2',T(17,40),'A',T(18,55),T(19,40),1,0,0,4),
 ('Olentangy','AAAA','R2',T(17,55),'B',T(19,10),T(19,55),1,1,0,5),
 ('Lakota West','AAAAA','L',T(18,10),'C',T(19,25),T(20,10),2,0,0,6),
]
AWARDS1=T(16,30); AWARDS2=T(20,45); LAST3=('Lebanon','Olentangy','Lakota West'); EARLY_OUT=T(17,15)+float(os.environ.get('EARLY_DELAY','0'))   # EARLY_DELAY=15 -> early trucks start leaving 5:30
def ready_time(i,cls,nm):
    base=(AWARDS1+22+i*1.5) if cls in('A','AA') else (AWARDS2+22+(i-11)*1.5)
    return base+(15 if nm in LAST3 else 0)
def arrival(nm,cls,ci,wus):   # first truck on site
    if nm=='Lakota West': return T(15,25)          # whole crew ~1 h before the 4:30 awards
    return ci-30                                   # trucks + band arrive in the ~30 min before check-in (Jarrett, Oct 18)
SEAT=(805,-540)
# ---------------- geometry ----------------
def plen(p): return sum(math.dist(p[i],p[i+1]) for i in range(len(p)-1))
def P2(a): return (float(a[0]),float(a[1]))
GATE_A=(71,364); GATE_B=(411,340); GATE_C=(1171,368); GATE_D=(1512,-240); GATE_E=(1422,-1268)
belvo_w=[(-200,394),(-73,394),(51,383)]
belvo_e=lambda x0,x1:[(float(x),386+0.01*x) for x in np.linspace(x0,x1,6)]
gebhart=[(1566,404),(1564,364),(1559,297),(1547,168),(1521,-181),(1500,-462),(1484,-685),(1470,-870),(1448,-1180),(1438,-1321)]
def geb(y0,y1):
    pts=[p for p in gebhart if min(y0,y1)-1<=p[1]<=max(y0,y1)+1]
    ys=[p[1] for p in gebhart[::-1]]; xs=[p[0] for p in gebhart[::-1]]
    return [(float(np.interp(y0,ys,xs)),y0)]+(pts if y1<y0 else pts[::-1])+[(float(np.interp(y1,ys,xs)),y1)]
drive_up=[(516,-31),(470,45),(430,110),(406,148),(398,170),(400,250),GATE_B,(420,385)]   # Gate B drive, northbound
busLotIn=[GATE_E,(1350,-1262),(1290,-1252),(1185,-1247)]          # entrance drive centre (KML v4 'Bus Lot')
busLotOut=busLotIn[::-1]
lotC_in=[GATE_C,(1161,282),(1211,278),(1284,247),(1328,211),(1338,170)]
LN=O['No Traffic Lane']; north=sorted(LN[0:8]); south=sorted(LN[8:17])
def interp(pl,x):
    for (x1,y1),(x2,y2) in zip(pl,pl[1:]):
        if x1<=x<=x2: return y1+(y2-y1)*(x-x1)/(x2-x1)
    return pl[0][1] if x<pl[0][0] else pl[-1][1]
laneN=lambda x:interp(north,x); laneS=lambda x:interp(south,x); laneC=lambda x:(laneN(x)+laneS(x))/2
laneSpt=lambda x:(x,laneS(x)+9); laneNpt=lambda x:(x,laneN(x)-7)
# --- truck rows (Spectator Lines 1/2 = KML Lane 5/6); param t runs west->east from a
ROWS={'R1':((92.,-62.),(522.,-51.)),'R2':((93.,-123.),(550.,-112.))}
TEND={('R1','N'):411,('R1','S'):423,('R2','N'):445,('R2','S'):447}
def rowgeom(r):
    a=np.array(ROWS[r][0]);b=np.array(ROWS[r][1]);u=(b-a)/np.linalg.norm(b-a);n=np.array([-u[1],u[0]]); return a,u,n
def rowpt(r,side,t,off=None):   # centre of this side's strip at row parameter t (strips defined below, after lineY)
    a,u,n=rowgeom(r); x=float((a+u*t)[0]); return (x,strip_y(STRIP[(r,side)],x,0.5))
def lineY(name,x):
    p=N[name]; (x1,y1),(x2,y2)=p[0],p[-1]; return y1+(y2-y1)*(x-x1)/(x2-x1)
L4='Lot B - Lane 4 Double 35 Spots North 37 Spots South'; L5='Lot B - Lane 5 Double 47 Spots North 48 Spots South'
L6='Lot B - Lane 6 Double 51 Spots North South'; L7='Lot B - Lane 7 Single 26 Spots North'
ZT=lambda x:lineY(L5,x)+18; ZB=lambda x:lineY(L6,x)-18     # truck zone: north stall end of Lane 5 .. south stall end of Lane 6 (cone line on the north edge)
STRIP={('R1','N'):0,('R1','S'):1,('R2','N'):2,('R2','S'):3}  # four equal strips, ~24-25 ft each
def strip_y(k,x,f): return ZT(x)-(k+f)*(ZT(x)-ZB(x))/4
_drv=[(516,-31),(558,-104),(573,-188)]
def drive_x(y): return float(np.interp(-y,[-p[1] for p in _drv],[p[0] for p in _drv]))
AISLE_OLD={('R1','N'):lambda x:(lineY(L4,x)+lineY(L5,x))/2,('R1','S'):lambda x:(lineY(L5,x)+lineY(L6,x))/2,
       ('R2','N'):lambda x:(lineY(L5,x)+lineY(L6,x))/2,('R2','S'):lambda x:(lineY(L6,x)+lineY(L7,x))/2}
AISLE={k:(lambda x,kb=(0 if k[0]=='R1' else 2):strip_y(kb,x,1.0)) for k in STRIP}   # walk lane = boundary between the two strips of a row
AISLE_E={k:(drive_x(AISLE[k](525))-13,AISLE[k](525)) for k in STRIP}                   # where that walk lane meets the drive
SWD=[(502,53),(571,-69),(582,-87),(591,-120),(593,-151),(595,-166)]                     # sidewalk on the school side of the drive
def sw_x(y): return float(np.interp(-y,[-p[1] for p in SWD],[p[0] for p in SWD]))
def link_down(my): return [p for p in SWD if p[1]>my]+[(sw_x(my),my)]
def link_up(my): return [p for p in SWD[::-1] if p[1]<my]+[(sw_x(my),my)]
ROW_EXIT={'R1':(540,-58),'R2':(566,-116)}
EXTRA={'R1':48,'R2':65,'C_early':50,'C_late':65}
LAYOUT={('R1','N'):['National Trail','Grant County','Alter','Franklin'],('R1','S'):['Grove City Christian','Butler','Taylor','Mason County'],
        ('R2','N'):['John Hardin','Waynesville','Piqua'],('R2','S'):['Fairborn','Lebanon','Olentangy']}
# --- Lot C lanes (sliced from 'Lot C - Usable Space'); s along the lot (south = larger), w across (east = larger)
cu=np.array([0.28510647,-0.95849585]); cn=np.array([0.95849585,0.28510647])
CL={1:(1256,1276,321,526),2:(1276,1296,303,512),3:(1296,1316,285,497),4:(1316,1336,267,483),5:(1336,1356,250,406)}
CLAYOUT={1:['Madison','West Carrollton'],2:['Colerain'],3:['Brookville'],4:['Carroll'],5:['Kings']}
cpt=lambda s,w:P2(cu*s+cn*w)
C_TIP=(1350,150); C_EXIT=[(1395,-150),(1405,-185),(1430,-225),GATE_D]
# --- Exit Only row (bus drop curb in front of Warm Up A/B)
EPL=[(487.0,81.0),(765.0,266.0),(781.0,302.0),(792.0,350.0)]
def Epos(sd,off):
    acc=0
    for (x1,y1),(x2,y2) in zip(EPL,EPL[1:]):
        L=math.hypot(x2-x1,y2-y1)
        if acc+L>=sd or (x2,y2)==EPL[-1]:
            dx,dy=(x2-x1)/L,(y2-y1)/L; return (x1+dx*(sd-acc)+dy*off, y1+dy*(sd-acc)-dx*off)
        acc+=L
E_IN=[(402,250),(398,170),(406,148),(445,115),(487,81)]
def E_out(sd): return [Epos(sd,6),Epos(sd+30,-4),Epos(395,-4),(792,350),(795,386)]+belvo_e(800,1529)
WALK_E=[(469,66),(488,38),(536,-45)]
# --- bus drop-offs drawn in KML v3
BUS_AB=N['Lot A or B Bus Drop Off']                 # Gate B -> down the drive -> left into the Exit Only row -> out to Belvo
BD0=np.array(N['Lot A or B Drop off point'][0]); BD1=np.array(N['Lot A or B Drop off point'][-1]); bdu=(BD1-BD0)/np.linalg.norm(BD1-BD0)
def ab_drop(b): return P2(BD1-bdu*(22+b*46))        # lead bus to the far (NE) end, the rest queue behind
BUS_C=N['Lot C Bus Drop Off Path']                  # Gate C -> Lot C tip -> down the west side -> Lot C exit -> Gate D
CQ=[BUS_C[4],BUS_C[5]]+[P2(p) for p in N['Lot C Drop Off Spot']]   # queue polyline ending at the far (south) end of the drop spot
def along_back(pl,dist):   # point `dist` ft back from the end of polyline pl, and the path from pl[0] to it
    acc=0; pts=pl[::-1]
    for i in range(len(pts)-1):
        L=math.dist(pts[i],pts[i+1])
        if acc+L>=dist:
            f=(dist-acc)/L; q=(pts[i][0]+(pts[i+1][0]-pts[i][0])*f,pts[i][1]+(pts[i+1][1]-pts[i][1])*f)
            return q,[P2(p) for p in pts[i+1:][::-1]]+[q]
        acc+=L
    return P2(pl[0]),[P2(pl[0])]
def c_drop(b): return along_back(CQ,22+b*46)
SW=[(728,208),(505,73),(499,66),(502,53)]           # 'Main Sidewalk Around School' along the drop curb and down the east side of the drive
def to_sidewalk(p):
    a=np.array(SW[0]);b=np.array(SW[1]);d=b-a;t=max(0,min(1,np.dot(np.array(p)-a,d)/np.dot(d,d))); return P2(a+d*t)
# --- band paths from KML v2
PW=N['Path from warm up A, B, and C to performance - South Lot Plan']   # (609,187) ... (773,-205)
ENT=N['Main Band Entrance to Staging'][::-1][1:]                         # (771,-231) ... (677,-379) next-band staging
ONF=N['Band Enters To Peform']; EX2=N['Band Exit Option 2, Same as Entrance']
WU={'A':(545,250),'B':(655,262),'C':(1045,287)}
# ---------------- bus lot (38 reverse-angle bays, fill from the east) ----------------
# KML v4 'Bus Lot': two rows of 45-degree bays facing a centre lane where the lot is >= 92 ft deep, one south row along a north-side lane where it is narrower
_BL=N['Bus Lot']; BL_N=sorted([tuple(p) for p in _BL[3:7]]); BL_S=sorted([tuple(p) for p in _BL[9:13]])
def _iy(pl,x):
    for (x1,y1),(x2,y2) in zip(pl,pl[1:]):
        if x1<=x<=x2: return y1+(y2-y1)*(x-x1)/(x2-x1)
    return pl[0][1] if x<pl[0][0] else pl[-1][1]
def bl_lane(x):
    n,s_=_iy(BL_N,x),_iy(BL_S,x); return (n+s_)/2 if n-s_>=92 else n-12
BAYS=[]
for x in np.arange(1135,560,-17.0):
    n,s_=_iy(BL_N,x),_iy(BL_S,x); ly=bl_lane(x)
    rows=([+1,-1] if n-s_>=92 else [-1]) if n-s_>=58 else []
    for sg in rows:
        c=(float(x-6),float(ly+sg*28.7)); BAYS.append({'c':c,'aisle':(float(x+8),float(ly)),'free':-1e9})
BAYS.sort(key=lambda b:-b['c'][0])   # fill from the east (entrance) end
def lot_lane(x_to): return [(float(x),float(bl_lane(x))) for x in np.arange(1150,x_to,-60)]
OVF=[{'c':(1310.0,-1150.0+k*50),'free':-1e9,'ovf':True} for k in range(14)]   # buses pull in from a side lane at x 1355, so none drives through another   # grass overflow (KML 'Grass Overflow', via Gate E), column heading north
OVF_USED=[]
def buslot_in(t,pre,leave):
    arr=t+plen(pre+[(1160,-1262),(1120,-1272)])/ROAD
    cand=[k for k,b in enumerate(BAYS) if b['free']<=arr]
    if not cand:   # bus lot full -> grass overflow
        k=[i for i,o in enumerate(OVF) if o['free']<=arr][-1]; o=OVF[k]; o['free']=leave+1.0; OVF_USED.append((arr,leave))
        side=(1355.0,o['c'][1]); path=(pre[:-5] if pre[-5:]==busLotIn else pre)+[GATE_E,(1343,-1250),(1355,-1205),side]
        legs=[(t,path,ROAD),(t+plen(path)/ROAD,[side,o['c']],250)]; return legs,{'c':o['c'],'aisle':side,'ovf':True}
    k=cand[0]
    bay=BAYS[k]; bay['free']=leave+1.0
    legs=[(t,pre+lot_lane(bay['aisle'][0])+[bay['aisle']],ROAD)]
    t2=t+max(0.2,plen(legs[0][1])/ROAD)+0.2
    legs.append((t2,[bay['aisle'],bay['c']],250)); return legs,bay      # pull in forward at 45 degrees
def buslot_out_legs(bb,leave):
    if bb.get('ovf'): return [(leave,[bb['c'],bb['aisle'],(1355,-1205),(1343,-1250),GATE_E]+geb(-1268,404),ROAD)]
    back=[bb['c'],bb['aisle']]; t2=leave+plen(back)/150+0.2                # back out into the lane, then east to Gate E
    return [(leave,back,150,'rev'),(t2,[bb['aisle']]+lot_lane(bb['aisle'][0])[::-1]+busLotOut+geb(-1268,404),ROAD)]
def tobus(start,board): return [start,(830,-600),(870,-700)]+[p for p in O['Path From Bus Lot ( shuttle available )'] if p[1]<-700]+[board]
# ---------------- entity helpers ----------------
entities=[]
def add(kind,name,legs,extra=None,size=None):
    e={'kind':kind,'name':name,'legs':[]}
    for lg in legs:
        t0,pts,spd=lg[0],[P2(p) for p in lg[1]],lg[2]; d={'t0':float(t0),'t1':float(t0+max(0.2,plen(pts)/spd)),'pts':pts}
        if len(lg)>3: d['rev']=1
        e['legs'].append(d)
    if size: e['size']=size
    if extra: e.update(extra)
    entities.append(e); return e
def end_t(lg): return lg[0]+max(0.2,plen(lg[1])/lg[2])
BAYPOLYS=[]; info={}
def kinds_of(nm):
    b=[x for x in bands if x[0]==nm][0]; return ['semi']*b[7]+['box']*b[8]+['trailer']*b[9]
# ---------------- layout: every band's bay ----------------
for (r,side),names in LAYOUT.items():
    pos=0; te=TEND[(r,side)]
    for nm in names:
        kinds=kinds_of(nm); L=sum(LEN[k] for k in kinds)+5*(len(kinds)-1)+EXTRA[r]
        front=te-pos; rear=front-L
        info[nm]={'area':r,'side':side,'front':front,'rear':rear,'kinds':kinds,'lotpt':rowpt(r,side,rear+EXTRA[r]/2)}
        k=STRIP[(r,side)]; xr=rowpt(r,side,rear)[0]; xf=rowpt(r,side,front)[0]
        pts=[(xr,strip_y(k,xr,1)),(xf,strip_y(k,xf,1)),(xf,strip_y(k,xf,0)),(xr,strip_y(k,xr,0))]   # pts[0] = rear corner on the strip's south edge (label sits inside)
        BAYPOLYS.append({'name':nm,'style':'truck','pts':pts})
        pos+=L
for k,names in CLAYOUT.items():
    w0,w1,s0,s1=CL[k]; front=s1
    for nm in names:
        kinds=kinds_of(nm); cls=[x for x in bands if x[0]==nm][0][1]
        L=sum(LEN[v] for v in kinds)+5*(len(kinds)-1)+(EXTRA['C_early'] if cls in('A','AA') else EXTRA['C_late'])
        info[nm]={'area':'C','lane':k,'front':front,'rear':front-L,'kinds':kinds,'w':(w0+w1)/2,'lotpt':cpt(front-L+25,(w0+w1)/2)}
        BAYPOLYS.append({'name':f'C{k} {nm}','style':'truck','pts':[cpt(front,w0),cpt(front,w1),cpt(front-L,w1),cpt(front-L,w0)]}); front-=L
# Lakota West line: KML 'Lakota West parking' (1340 -> 1071) continued west along the south curb to x 850; parked west -> east: semi, semi, 6 buses
LWL=[laneSpt(850),laneSpt(900),laneSpt(950),laneSpt(1000),(1071.0,-170.0),(1247.0,-216.0),(1340.0,-232.0),(1398.0,-236.0)]   # east end runs a little into the wide Lot C exit (OK per Jarrett)
def along(pl,d):
    acc=0
    for a,b in zip(pl,pl[1:]):
        L=math.dist(a,b)
        if acc+L>=d: f=(d-acc)/L; return (a[0]+(b[0]-a[0])*f,a[1]+(b[1]-a[1])*f),math.atan2(b[1]-a[1],b[0]-a[0])
        acc+=L
    return P2(pl[-1]),0.0
_LWT=sum(math.dist(a,b) for a,b in zip(LWL,LWL[1:])); _E=_LWT-12
# west -> east: 6 buses (front), 10 ft gap, semi 1, 40 ft crew space, semi 2, 40 ft crew space at the east end (equipment goes east to Warm Up C)
LWD=[_E-188,_E-76]+[_E-254-46*(5-b) for b in range(6)]   # arc distance of each vehicle centre from the west end; bus b=0 (first in) farthest west
LWPOS={'d':LWD,'semi1':along(LWL,LWD[0]),'semi2':along(LWL,LWD[1]),'bus':[along(LWL,d) for d in LWD[2:]]}
info['Lakota West']={'area':'L','lotpt':P2(np.array(along(LWL,LWD[0]-44)[0])+np.array([0,14])),'kinds':['semi','semi']}
early_B=[b[0] for b in bands if info[b[0]]['area']=='R1']
early_D=[b[0] for b in bands if b[1] in('A','AA') and info[b[0]]['area']=='C']
def truck_out_time(i,nm,cls):   # early trucks: one 90-s queue per exit gate from 5:15
    if cls in('A','AA'): return EARLY_OUT+1.5*(early_B.index(nm) if nm in early_B else early_D.index(nm))
    return ready_time(i,cls,nm)+12
# ---------------- vehicles ----------------
BUSREQ=[]
for i,(nm,cls,area,ci,wu,wus,perf,ns,nb,nt,nbus) in enumerate(bands):
    I=info[nm]; arr=arrival(nm,cls,ci,wus); dep=truck_out_time(i,nm,cls); I['arr']=arr; I['dep']=dep
    if area in('R1','R2'):
        r,side=area,I['side']; pos=I['front']
        for j,k in enumerate(I['kinds']):
            L=LEN[k]; park=rowpt(r,side,pos-L/2); pos-=L+5
            y0=rowpt(r,side,-12)
            inn=[(arr+j*0.4,belvo_w+[GATE_A,(70,330),(70,y0[1]+8),y0,park],LOT)]
            out=[park,rowpt(r,side,TEND[(r,side)]+8),ROW_EXIT[r]]+(drive_up if r=='R1' else [(558,-104)]+drive_up)+belvo_e(430,1529)
            add('truck',f'{nm} {k}',inn+[(dep+j*0.3,out,LOT)],extra={'vkind':k,'band':nm})
    elif area=='C':
        w=I['w']; pos=I['front']
        for j,k in enumerate(I['kinds']):
            L=LEN[k]; park=cpt(pos-L/2,w); pos-=L+5
            inn=[(arr+j*0.4,belvo_e(-200,1150)+lotC_in+[C_TIP,cpt(CL[I['lane']][2]-8,w),park],LOT)]
            out=[park,cpt(CL[I['lane']][3]+12,w)]+C_EXIT+geb(-240,404)
            add('truck',f'{nm} {k}',inn+[(dep+j*0.3,out,LOT)],extra={'vkind':k,'band':nm})
    else:   # Lakota West: 2 semis on the south side of the lane, from Gate D heading west
        for j,(c,hd) in enumerate([LWPOS['semi1'],LWPOS['semi2']]):   # first semi in takes the far (west) spot
            park=c; app=[along(LWL,LWPOS['d'][j]+60)[0],along(LWL,LWPOS['d'][j]+25)[0]]
            inn=[(arr+j*0.5,geb(404,-240)+[GATE_D,(1480,laneC(1480)),(1400,laneC(1400))]+app+[park],LANE10)]
            out=[park,P2(np.array(park)+np.array([-40,8]))]+[laneSpt(xx) for xx in (820,760,700,640)]+[(606,-232),(597,-227),(573,-188),(558,-104)]+drive_up+belvo_e(430,1529)
            add('truck',f'{nm} semi {j+1}',inn+[(dep+j*1.5,out,LANE10)],extra={'vkind':'semi','band':nm})
    # ---- buses: drop, then park in the bus lot; the band walks to the bus lot after awards
    tb0=arr+3; I['drop']=[]
    for b in range(nbus):
        tb=tb0+b*0.6; leave=ready_time(i,cls,nm)+14+b*0.4
        if area in('R1','R2'):     # Gate B -> left into the Exit Only row -> drop in front of Warm Up A/B -> Belvo -> Gebhart -> Gate E
            drop=ab_drop(b)
            l1=(tb,belvo_w+belvo_e(60,380)+BUS_AB[:3]+[P2(BD0),drop],ROAD)
            t1=end_t(l1)+3; pre=[drop,P2(BD1)]+BUS_AB[4:]+belvo_e(800,1529)+geb(404,-1268)+busLotIn
        elif nm=='Lakota West':    # buses park in the same line as the semis (east of them); the band boards right there after awards
            drop=LWPOS['bus'][b][0]; app=[laneNpt(1300),laneNpt(drop[0]+70),along(LWL,LWD[2+b]+25)[0]]   # pass the parked semis on the lane's north half
            l1=(tb,geb(404,-240)+[GATE_D,(1480,laneC(1480)),(1400,laneC(1400))]+app+[drop],LANE10)
            I['drop'].append(drop); I.setdefault('drop_t',[]).append(end_t(l1)); I['board']=LWPOS['bus'][0][0]
            lv=ready_time(i,cls,nm)+4+b*0.5
            out=[drop,P2(np.array(drop)+np.array([0,14]))]+[laneNpt(xx) for xx in (820,760,700,640)]+[(606,-232),(597,-227),(573,-188),(558,-104)]+drive_up+belvo_e(430,1529)
            add('bus',f'{nm} bus {b+1}',[l1,(lv,out,LANE10)],extra={'band':nm}); continue
        else:                      # Lot C bands (Lakota West used this until Oct 18): KML 'Lot C Bus Drop Off Path' — Gate C, down Lot C's west side, drop, out Gate D -> Gebhart -> Gate E
            drop,approach=c_drop(b)
            l1=(tb,belvo_e(-200,1150)+BUS_C[:4]+approach,ROAD if False else LOT)
            t1=end_t(l1)+3; pre=[drop,CQ[-1],(1350,-178),(1392,-198),(1432,-228),GATE_D]+geb(-242,-1268)+busLotIn   # swing wide through the Lot C exit, clear of Lakota's semis
        I['drop'].append(drop); I.setdefault('drop_t',[]).append(end_t(l1))
        BUSREQ.append((t1+plen(pre)/ROAD,t1,pre,leave,l1,nm,b))   # bus-lot bays are assigned below, in arrival order
# ---- bus lot / grass overflow assignment in true arrival order
for arr_lot,t1,pre,leave,l1,nm,b in sorted(BUSREQ,key=lambda r:r[0]):
    l2,bb=buslot_in(t1,pre,leave); info[nm]['board']=bb['c']
    add('bus',f'{nm} bus {b+1}',[l1]+l2+buslot_out_legs(bb,leave),extra={'band':nm})
# ---------------- bands walking ----------------
def aisle_route(nm):   # bay work space -> its aisle -> aisle mouth at the drive
    I=info[nm]; key=(I['area'],I['side']); x=I['lotpt'][0]; xm=AISLE_E[key][0]-25
    return [I['lotpt'],(x,AISLE[key](x)),(xm,AISLE[key](xm)),AISLE_E[key]]
for i,(nm,cls,area,ci,wu,wus,perf,ns,nb,nt,nbus) in enumerate(bands):
    I=info[nm]; lotpt=I['lotpt']; students={'A':45,'AA':70,'AAA':95,'AAAA':150,'AAAAA':200}[cls]
    size=max(6,int(14*ns+8*nb+5*nt+(nbus*45)/40)); legs=[]
    if area in('R1','R2'):
        out=aisle_route(nm); key=(area,I['side'])
        my=AISLE_E[key][1]; link=link_down(my)
        walk_in=[I['drop'][0],to_sidewalk(I['drop'][0])]+SW[1:]+link+out[::-1]     # follow the sidewalk around the school, cross at the aisle mouth
        toWU=out+link[::-1]+SW[1:][::-1]+[(624,156),(609,187),WU[wu]]
        back_link=link_up(my)
        back=EX2[1:]+[(597,-200),(582,-166)]+back_link+out[::-1]
        tostands=out+[(581,-175),(617,-211),(728,-213),(773,-205),(800,-300),(840,-400),SEAT]
    elif area=='C':
        w=I['w']; north_end=cpt(CL[I['lane']][2]-8,w); south_end=cpt(CL[I['lane']][3]+10,w)
        walk_in=[I['drop'][0],cpt(float(np.dot(cu,I['drop'][0])),1256),lotpt]
        toWU=[lotpt,north_end,C_TIP]+O['Lot C path to Warmup C']+[WU['C']]
        back=EX2[1:]+[(834,-179),(913,-154),(1062,-154),(1300,-200),(1385,-160),south_end,lotpt]
        tostands=[lotpt,south_end,(1385,-160),(1300,-200),(1062,-154),(913,-154),(834,-179),(800,-300),(840,-400),SEAT]
    else:
        walk_in=[I['drop'][0],lotpt]
        toWU=[lotpt,(1340,-205),(1385,-160),(1395,-120)]+O['Lot C path to Warmup C']+[WU['C']]
        back=EX2[1:]+[(834,-179),(913,-154),(1062,-154),lotpt]
        tostands=[lotpt,(1062,-154),(913,-154),(834,-179),(800,-300),(840,-400),SEAT]
    toField=([WU['C'],(1023,284),(787,278),(624,156)]+PW[1:] if wu=='C' else [WU[wu]]+PW)+ENT
    legs.append((max(I['drop_t'])+0.5,walk_in,WALK))   # kids start once the last bus has pulled up
    if nm=='Lakota West':   # football band exhibition before the 4:30 awards, then back to the lane
        exh=[lotpt]+[laneNpt(x) for x in (1150,1062,992,913,834)]+[(773,-205)]+ENT
        legs+=[(T(16,0),exh,WALK),(T(16,13),ONF,WALK),(T(16,24),[ONF[-1]]+EX2[1:]+[(834,-179),(913,-154),(1062,-154),lotpt],WALK)]
    legs.append((wus-max(6,plen(toWU)/WALK),toWU,WALK))
    legs.append((perf-4-plen(toField)/WALK,toField,WALK))   # arrive in next-band staging ~4 min before stepping off
    legs.append((perf-1,ONF,WALK))
    legs.append((perf+10,[ONF[-1]]+back,WALK))
    t_back=perf+10+plen([ONF[-1]]+back)/WALK
    legs.append((t_back+15,tostands,WALK))
    pick=ready_time(i,cls,nm)
    if nm=='Lakota West':   # trucks and buses side by side in the lane
        legs.append((pick-27,tostands[::-1],WALK)); legs.append((pick,[lotpt,I['board']],WALK))
    elif nm in LAST3:   # instruments still out: trucks first, then the walk to the bus lot
        legs.append((pick-27,tostands[::-1],WALK)); legs.append((pick-3,tostands[:-1]+tobus(SEAT,I['board']),WALK))
    else: legs.append((pick-2,tobus(SEAT,I['board']),WALK))
    legs.sort(key=lambda l:l[0])
    add('band',nm,legs,size=size,extra={'students':students,'cls':cls})
    # props / pit crew: trucks -> prop staging -> field -> back
    if area in('R1','R2'):
        stage=(671,-316); toStage=aisle_route(nm)+[(581,-175),(617,-211),(728,-213),(773,-198),(779,-335),(682,-340),stage]; field_in=[stage,(648,-320),(642,-374),(660,-470)]
    else:
        stage=(820,-395); toStage=tostands[:-3]+[(800,-300),(812,-345),stage]; field_in=[stage,(790,-420),(712,-470)]
    plegs=[(perf-16-plen(toStage)/150,toStage,150),(perf-1,field_in,150),(perf+12,field_in[::-1]+toStage[::-1][1:],150)]
    add('props',f'{nm} props',plegs,size={'A':8,'AA':9,'AAA':11,'AAAA':13,'AAAAA':15}[cls],extra={'band':nm,'cls':cls})
legs=[(T(19,45),[(600,150),(471,75),(565,-98),(594,-208),(767,-208),(780,-267),(778,-349)],WALK),(T(20,28),[(778,-349),(766,-372),(676,-420),(676,-540)],WALK),(T(20,40),[(676,-540),(676,-690),(600,-712),(545,-719)],WALK),(T(20,43),[(545,-719),(520,-700),(520,-540)],WALK)]
add('band','Miamisburg (host)',legs,size=16,extra={'students':150,'cls':'HOST'})
# ---------------- static layers ----------------
K=dict(O); K.update(N)
for old,new in (('Warm up A','Warm Up A'),): K[old]=N[new]
BAYPOLYS.append({'name':'Lot A: SPECTATORS (110)','style':'spec','pts':O['Truck Lot A']})
BAYPOLYS.append({'name':'North rows: SPECTATORS (Lot B Lanes 1-4)','style':'spec','pts':[(88,190),(372,190),(372,160),(395,152),(422,8),(88,-14)]})
_bn=np.array([-bdu[1],bdu[0]]); BAYPOLYS.append({'name':'bus drop (Lot A/B bands)','style':'bus','pts':[P2(BD0+_bn*6),P2(BD1+_bn*6),P2(BD1-_bn*6),P2(BD0-_bn*6)]})
_c0=np.array(CQ[-2]);_c1=np.array(CQ[-1]);_cu=(_c1-_c0)/np.linalg.norm(_c1-_c0);_cn=np.array([-_cu[1],_cu[0]]); BAYPOLYS.append({'name':'bus drop (Lot C + Lakota)','style':'bus','pts':[P2(_c0+_cn*6),P2(_c1+_cn*6),P2(_c1-_cn*6),P2(_c0-_cn*6)]})
BAYPOLYS.append({'name':'Lakota West: 2 semis + 6 buses','style':'truck','pts':[P2(np.array(p)+np.array([0,7])) for p in LWL]+[P2(np.array(p)-np.array([0,7])) for p in LWL[::-1]]})
SPEC=[k for k in N if k.startswith('Spectator Path')][0]
PATHS=['Path from warm up A, B, and C to performance - South Lot Plan','Path back to Lot B - South Lot Plan',SPEC,'Main Sidewalk Around School',
       'Main Band Entrance to Staging','Band Exit Option 2, Same as Entrance','Lot A or B Bus Drop Off','Lot C Bus Drop Off Path','Prop Staging Path for Next Band','Do Not Enter, Moveable - South Lot PLan']
def strip(name,side,depth=18):   # stall row beside a KML lane line (side +1 = north)
    p=N[name]; a=np.array(p[0],float); b=np.array(p[-1],float); u=(b-a)/np.linalg.norm(b-a); n=np.array([-u[1],u[0]])*side
    return [P2(a),P2(b),P2(b+n*depth),P2(a+n*depth)]
BAYPOLYS+= [{'name':'Lane 4 S (37): spectators','style':'spec','pts':strip(L4,-1)},
            {'name':'cone line (north edge of truck area)','style':'cone','pts':[(92,ZT(92)),(505,ZT(505)),(505,ZT(505)-2),(92,ZT(92)-2)]},
            {'name':'Lane 7 (26): blocked, reserve handicap','style':'cone','pts':strip(L7,+1)},
            {'name':'Lane 8 N (23): handicap','style':'spec','pts':strip('Lot B - Lane 8 Double 23 Spots North 17 Spots South handicap',+1)}]
static={'kml':K,'bays':[{'name':b['name'],'style':b.get('style',''),'pts':[P2(p) for p in b['pts']]} for b in BAYPOLYS],'awards':[AWARDS1,AWARDS2],'posts':[],'paths':PATHS,
        'scenario':'South Lot Plan','overflow_buses':len(OVF_USED),'buslot_cap':len(BAYS),'row1_north_opens':EARLY_OUT+1.5*len(early_B)}
json.dump({'entities':entities,'static':static,
           'bands':[dict(zip(['name','cls','area','checkin','wu','wustart','perform','semis','boxes','trailers','buses'],b)) for b in bands],
           'trucks':{nm:{'in':info[nm]['arr'],'out':info[nm]['dep'],'area':info[nm]['area']} for nm in info},
           'lotlabel':{nm:(f"Row {I['area'][1]} {I['side']} (Lane {4+int(I['area'][1])})" if I['area'] in('R1','R2') else f"Lot C L{I['lane']}" if I['area']=='C' else 'Lane (Gate D)') for nm,I in info.items()}},
          open(os.environ.get('OUT','out/anim_south.json'),'w'))
if OVF_USED: print(f'GRASS OVERFLOW used by {len(OVF_USED)} buses, {(10+int(min(a for a,b in OVF_USED)//60)-1)%12+1}:{int(min(a for a,b in OVF_USED)%60):02d} to {(10+int(max(b for a,b in OVF_USED)//60)-1)%12+1}:{int(max(b for a,b in OVF_USED)%60):02d}')
print(len(entities),'entities ->',os.environ.get('OUT','out/anim_south.json'),'| early trucks leave from',f"{(10+int(EARLY_OUT//60)-1)%12+1}:{int(EARLY_OUT%60):02d}")
