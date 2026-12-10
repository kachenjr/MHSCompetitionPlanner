"""ALL PLANS, one generator (Oct 18 overnight run).
   PLAN   = north_a | north_flip | north_flip_b | north_b | south | south_v2 | south_hc | south_v2hc        DEMAND = expected | heavy
   -> out/plan_<PLAN>_<DEMAND>.json  (same entity format as gen.py / gen_south.py, plus kind 'car' = spectator cars)
 Common to every plan (so the comparison isolates Lots A/B): Lot C five straight lanes, Lakota West line in the lane (buses front, semis back),
 bus lot from KML v4 (south row filled first, then the north row), arrivals 30 min before check-in, early trucks out 5:15 (90 s apart per gate),
 spectator demand model, handicap rules.
 north_a  = prior crew's deck (North Lot Plan): Lot A 5 lanes x ~24 ft (early bands, then Lebanon/Olentangy), Lot B 5 lanes x ~20 ft (4 late bands),
            buses drop on the Exit Only row in front of Warm Up A/B, then park in the bus lot. Spectators: Lot B lanes 3S-7 + Lane 9, all via Gate B. No spectators in Lot A.
 north_b  = same, but Lot A/B bands' buses drop on the Lot B bus pull-through (Gate A in, out the egress wedge -> Gate B).
 south    = South Lot Plan as of Oct 18 (4 equal ~24.5 ft truck strips on Lanes 5/6, Lot A + north rows spectators, Lane 5 N opens ~5:28).
 south_v2 = South, but Row 2 shrunk back to the painted stalls (18 ft each) and Row 1 shares Lane 5 + the whole middle aisle (~31 ft each);
            when Row 1 empties, BOTH sides of Lane 5 open to spectators (Lane 5 S is filled last: its aisle runs beside Row 2 N).
 south_hc / south_v2hc = the same plus two crew tweaks: evening handicap moves to the 22 east-most Lane 5 N stalls once Row 1 clears (keeps HC cars
            out of the Lane 7 aisle beside Row 2 S, where the late bands load), and Lane 4 S is filled last while Row 1 is loaded (its aisle runs beside Row 1 N)."""
import json, math, os, random, numpy as np
PLAN=os.environ.get('PLAN','south'); DEMAND=os.environ.get('DEMAND','expected')
# Lot A light poles (Oct 23, Jarrett): two lights on the A2 centre line (~x 155 and ~x 220), so no bay may straddle A2.
# LOTA_SPLIT=1: bays meet at A2 -- 3 north (between A1 and A2), 2 south (A2 to A3), all five late bands stay in Lot A.
# LOTA_SPLIT=2: 2 north + 2 south (roomier); Lebanon goes to Lot B lane 2 once the early bands there leave. 0 = old 5 equal lanes.
# LOTA_SPLIT=4 (Jarrett): lanes as before, but Fairborn and Lebanon stack nose-to-tail in Lebanon's old lane 4 (clear of the poles), Fairborn
#   at the east end, Lebanon behind it; each bay is half the lot long and takes in Fairborn's old lane 3 to the north (poles inside it, trucks never drive there).
# LOTA_SPLIT=3: 2 north + 2 south for Piqua/Fairborn/Lebanon/Waynesville; John Hardin parks at the west end of Lot B lane 5, behind Taylor (only ~94 ft free; Taylor is at the field when JH arrives, Butler in lane 4 is loading).
LOTA_SPLIT=os.environ.get('LOTA_SPLIT','4')   # live since Oct 23: option 4 (LOTA_SPLIT=0 = the old 5 equal lanes, which run Fairborn through the poles)
LOTA_KEEP_N, LOTA_KEEP_S = 4.0, 13.0   # keep-out strip around the A2 line: ft north / south of it (the x~155 light sits ~8 ft south of the line)
SOUTH=PLAN.startswith('south'); NORTH=not SOUTH; FLIP=PLAN in('north_flip','north_flip_b','north_flip_b2')   # flipped: early trucks in Lot B, late trucks in Lot A
PT=PLAN in('north_b','north_flip_b','north_flip_b2')
PTC=PLAN=='north_flip_b2'
V1X=PLAN=='north_flip_b'   # V1 refinements from the Oct 19 KML: Gate A trucks/buses only then blocked, late-show entrance via the wedge   # late day: spectator cars may enter Gate A -> west lane -> pull-through (one way) -> cut through B2's east end -> Lane 2 aisle   # buses drop on the Lot B pull-through instead of the Exit Only row
V2=PLAN in('south_v2','south_v2hc'); HCM=PLAN in('south_hc','south_v2hc')   # v2 = Row 2 narrowed; HCM = evening handicap moved to the east end of Lane 5 N
random.seed(1024)
O=json.load(open('data/kml.json')); N=json.load(open(next(f for f in ('data/kml_v4.json','data/kml_v3.json') if os.path.exists(f))))
for _f in ('data/kml_n1.json','data/kml_n2.json','data/kml_n3.json','data/kml_n4.json'):   # n4 (Oct 20): job locations (press box, ticket booth, home stand entrances, concessions, rental lights, prop barn)
      # Oct 19 North Lot planner KMLs (n2 adds Lane 10a/10b handicap); n3 (Oct 20): check-ins, hospitality, flag pole, picnic
    if os.path.exists(_f): N.update(json.load(open(_f)))   # Oct 19 North Lot planner KML: entrances, coned late-entry path, monitor post, judges, water
def T(h,m): return (h-10)*60+m
def fm(t): t=int(round(t)); return f"{(10+t//60-1)%12+1}:{t%60:02d}"
WALK=220; ROAD=1000; LOT=500; LANE10=880; CAR=550
LEN={'semi':72,'box':26,'trailer':44}
# ---------------- band table (vehicles from data/transportation.csv) ----------------
# Oct 20: warm-up and perform times = the official CompetitionSuite logistical schedule (were 15 min later / 5 min earlier from an older version).
# Official per band: Walk to Warm Up = warm-up -5, warm-up 45 min, Walk to Stadium = perform -20, Water = perform -15, At Gate = perform -10.
bands=[ # name, cls, south-area, checkin, wu, wustart, perform, semis, boxes, trailers, buses
 ('National Trail','A','R1',T(10,55),'A',T(11,55),T(13,0),0,0,1,1),
 ('Grant County','A','R1',T(11,10),'B',T(12,10),T(13,15),0,1,1,2),
 ('Madison','A','C',T(11,25),'C',T(12,25),T(13,30),0,1,0,2),
 ('Alter','A','R1',T(11,40),'A',T(12,40),T(13,45),0,1,0,1),
 ('Grove City Christian','AA','R1',T(12,10),'B',T(13,10),T(14,15),0,1,0,2),
 ('Colerain','AA','C',T(12,25),'C',T(13,25),T(14,30),1,0,0,3),
 ('Franklin','AA','R1',T(12,40),'A',T(13,40),T(14,45),1,0,0,3),
 ('Butler','AA','R1',T(12,55),'B',T(13,55),T(15,0),0,1,1,2),
 ('West Carrollton','AA','C',T(13,10),'C',T(14,10),T(15,15),0,1,0,2),
 ('Taylor','AA','R1',T(13,25),'A',T(14,25),T(15,30),0,1,1,2),
 ('Mason County','AA','R1',T(13,40),'B',T(14,40),T(15,45),0,1,0,2),
 ('Brookville','AAA','C',T(15,40),'C',T(16,40),T(17,45),0,1,1,3),
 ('John Hardin','AAA','R2',T(15,55),'A',T(16,55),T(18,0),1,0,0,3),
 ('Waynesville','AAA','R2',T(16,10),'B',T(17,10),T(18,15),0,1,1,3),
 ('Carroll','AAA','C',T(16,25),'C',T(17,25),T(18,30),0,1,0,2),
 ('Piqua','AAAA','R2',T(16,55),'A',T(17,55),T(19,0),1,0,0,4),
 ('Fairborn','AAAA','R2',T(17,10),'B',T(18,10),T(19,15),1,0,0,4),
 ('Kings','AAAA','C',T(17,25),'C',T(18,25),T(19,30),1,0,0,4),
 ('Lebanon','AAAA','R2',T(17,40),'A',T(18,40),T(19,45),1,0,0,4),
 ('Olentangy','AAAA','R2',T(17,55),'B',T(18,55),T(20,0),1,1,0,5),
 ('Lakota West','AAAAA','L',T(18,10),'C',T(19,10),T(20,15),2,0,0,6),
]
STUD={'A':45,'AA':70,'AAA':95,'AAAA':150,'AAAAA':200}
if NORTH:   # North Lot Plan areas: early Lot-A bands -> 'A', late Lot-B bands -> 'B', Lebanon/Olentangy -> 'A2' (Lot A after the early bands leave)
    A2BANDS=(('Lebanon','Olentangy') if LOTA_SPLIT=='2' else ('Olentangy',)) if PLAN in('north_a','north_flip','north_flip_b','north_flip_b2') else ('Lebanon','Olentangy')   # north_a: Lebanon takes the spare Lot B lane 1 (no pull-through in use)
    bands=[(b[0],b[1],{'R1':'A','R2':('A2' if b[0] in A2BANDS else 'B')}.get(b[2],b[2]))+b[3:] for b in bands]
AWARDS1=T(16,30); AWARDS2=T(21,0);   # official: A/AA awards 4:30; tabulation break 8:45; 3A/4A/5A awards & critique 9:00
LAST3=('Lebanon','Olentangy','Lakota West'); EARLY_OUT=T(17,15)
def ready_time(i,cls,nm):
    base=(AWARDS1+22+i*1.5) if cls in('A','AA') else (AWARDS2+22+(i-11)*1.5)
    return base+(15 if nm in LAST3 else 0)
_ARRSHIFT={k:float(v) for k,v in (x.split(':') for x in os.environ.get('ARRSHIFT','').split(',') if ':' in x)}   # experiment: ARRSHIFT="Olentangy:30" (min later; ALL=every band)
def arrival(nm,ci): return (T(15,25) if nm=='Lakota West' else ci-30)+_ARRSHIFT.get(nm,_ARRSHIFT.get('ALL',0) if nm!='Lakota West' else 0)
SEAT=(805,-540); ENTRANCE=(480,-262)
# ---------------- geometry helpers ----------------
def plen(p): return sum(math.dist(p[i],p[i+1]) for i in range(len(p)-1))
def P2(a): return (round(float(a[0]),1),round(float(a[1]),1))
GATE_A=(71,364); GATE_B=(411,340); GATE_C=(1171,368); GATE_D=(1512,-240); GATE_E=(1422,-1268)
belvo_w=[(-200,394),(-73,394),(51,383)]
belvo_e=lambda x0,x1:[(float(x),386+0.01*x) for x in np.linspace(x0,x1,6)]
# Oct 20: trucks and buses arrive from the EAST (I-75 -> SR 725 -> S Gebhart Church Rd -> right on Belvo Rd), as the host's director letter says;
# Lot A/B vehicles pass Gate C and Gate B and turn left at Gate A, Lot C vehicles take the first left (Gate C).
belvo_in_A=belvo_e(1529,80)+[(51,383)]
gebhart=[(1566,404),(1564,364),(1559,297),(1547,168),(1521,-181),(1500,-462),(1484,-685),(1470,-870),(1448,-1180),(1438,-1321)]
def geb(y0,y1):
    pts=[p for p in gebhart if min(y0,y1)-1<=p[1]<=max(y0,y1)+1]
    ys=[p[1] for p in gebhart[::-1]]; xs=[p[0] for p in gebhart[::-1]]
    return [(float(np.interp(y0,ys,xs)),y0)]+(pts if y1<y0 else pts[::-1])+[(float(np.interp(y1,ys,xs)),y1)]
DRIVE=[(402,250),(398,170),(406,148),(430,110),(470,45),(516,-31),(558,-104),(573,-188)]   # Gate B drive, north -> south
GB_OUT=[(410,170),(414,250),(420,340),(428,385)]   # Gate B outbound (east) lane; inbound uses the west lane x~402
drive_up=[(516,-31),(470,45),(430,110),(412,148)]+GB_OUT
def drive_x(y): return float(np.interp(-y,[-p[1] for p in DRIVE],[p[0] for p in DRIVE]))
def drive_to(y): return [p for p in DRIVE if p[1]>y]+[(drive_x(y),y)]
busLotIn=[GATE_E,(1350,-1262),(1290,-1252),(1185,-1247)]; busLotOut=busLotIn[::-1]
lotC_in=[GATE_C,(1161,282),(1211,278),(1284,247),(1328,211),(1338,170)]
LN=O['No Traffic Lane']; _ln=sorted(LN[0:8]); _ls=sorted(LN[8:17])
def interp(pl,x):
    for (x1,y1),(x2,y2) in zip(pl,pl[1:]):
        if x1<=x<=x2: return y1+(y2-y1)*(x-x1)/(x2-x1)
    return pl[0][1] if x<pl[0][0] else pl[-1][1]
laneN=lambda x:interp(_ln,x); laneS=lambda x:interp(_ls,x); laneC=lambda x:(laneN(x)+laneS(x))/2
laneSpt=lambda x:(x,laneS(x)+9); laneNpt=lambda x:(x,laneN(x)-7)
def lineY(name,x):
    p=N[name]; (x1,y1),(x2,y2)=p[0],p[-1]; return y1+(y2-y1)*(x-x1)/(x2-x1)
NM={k:[n for n in N if n.startswith(p)][0] for k,p in [('A1','Lot A Lane 1'),('A2','Lot A Lane 2'),('A3','Lot A Lane 3'),('A4','Lot A Lane 4'),('B1','Lot B Lane 1'),
     ('B2','Lot B - Lane 2'),('B3','Lot B - Lane 3'),('B4','Lot B - Lane 4'),('B5','Lot B - Lane 5'),('B6','Lot B - Lane 6'),('B7','Lot B - Lane 7'),('B8','Lot B - Lane 8'),('B9','Lot B - Lane 9'),('B10a','Lot B Lane 10a'),('B10b','Lot B Lane 10b')] if any(n.startswith(p) for n in N)}
LY=lambda k,x:lineY(NM[k],x)
EXTRA={'R':{'R1':48,'R2':65},'C_early':50,'C_late':65,'A':48,'A2':65,'B':65}
WU={'A':(545,250),'B':(655,262),'C':(1045,287)}
PW=N['Path from warm up A, B, and C to performance - South Lot Plan']
ENT=N['Main Band Entrance to Staging'][::-1][1:]; ONF=N['Band Enters To Peform']; EX2=N['Band Exit Option 2, Same as Entrance']; EX1=N['Band Exit Option 1, narrow 65" gate']
# ---------------- SOUTH truck strips ----------------
ROWS={'R1':((92.,-62.),(522.,-51.)),'R2':((93.,-123.),(550.,-112.))}
TEND={('R1','N'):411,('R1','S'):423,('R2','N'):445,('R2','S'):447}
STRIP={('R1','N'):0,('R1','S'):1,('R2','N'):2,('R2','S'):3}
def strip_edges(k,x):   # (north edge y, south edge y) of strip k at x
    t5=LY('B5',x)+18; b6=LY('B6',x)-18
    if V2:
        m=LY('B6',x)+18; c6=LY('B6',x)-3; s6=LY('B6',x)-24; e=[t5,(t5+m)/2,m,c6,s6]   # Row 1 = Lane 5 stalls + the middle aisle (~30 ft each); Row 2 = Lane 6 stalls overlapping 6 ft into the Lane 7 aisle (~21 ft each)
    else:
        w=(t5-b6)/4; e=[t5-i*w for i in range(5)]
    return e[k],e[k+1]
def strip_y(k,x,f): a,b=strip_edges(k,x); return a+(b-a)*f
def rowx(r,t): a=np.array(ROWS[r][0]);b=np.array(ROWS[r][1]);u=(b-a)/np.linalg.norm(b-a); return float((a+u*t)[0])
def rowpt(r,side,t): x=rowx(r,t); return (x,strip_y(STRIP[(r,side)],x,0.5))
WALKB={'R1':lambda x:strip_y(0,x,1.0),'R2':lambda x:strip_y(2,x,1.0)}   # students walk the boundary between a row's two strips
ROW_EXIT={'R1':(540,-58),'R2':(566,-116)}
SLAYOUT={('R1','N'):['National Trail','Grant County','Alter','Franklin'],('R1','S'):['Grove City Christian','Butler','Taylor','Mason County'],
         ('R2','N'):['John Hardin','Waynesville','Piqua'],('R2','S'):['Fairborn','Lebanon','Olentangy']}
SWD=[(502,53),(571,-69),(582,-87),(591,-120),(593,-151),(595,-166)]
def sw_x(y): return float(np.interp(-y,[-p[1] for p in SWD],[p[0] for p in SWD]))
def link_down(my): return [p for p in SWD if p[1]>my]+[(sw_x(my),my)]
def link_up(my): return [p for p in SWD[::-1] if p[1]<my]+[(sw_x(my),my)]
SW=[(728,208),(505,73),(499,66),(502,53)]
def to_sidewalk(p):
    a=np.array(SW[0]);b=np.array(SW[1]);d=b-a;t=max(0,min(1,np.dot(np.array(p)-a,d)/np.dot(d,d))); return P2(a+d*t)
# ---------------- NORTH truck lanes (prior crew's deck) ----------------
def NA_edges(k,x):  # Lot A: 5 lanes between the Lot A Lane 1 and Lane 3 lines (~120 ft)
    if LOTA_SPLIT in('1','2','3'):   # bays meet at A2, clear of the light poles on its centre line
        nn=3 if LOTA_SPLIT=='1' else 2; ns=2; m=LY('A2',x)
        if k<nn: t=LY('A1',x); b=m+LOTA_KEEP_N; w=(t-b)/nn; return t-k*w,t-(k+1)*w
        t=m-LOTA_KEEP_S; b=LY('A3',x); w=(t-b)/ns; j=k-nn; return t-j*w,t-(j+1)*w
    t=LY('A1',x); b=LY('A3',x); w=(t-b)/5; return t-k*w,t-(k+1)*w
def NB_edges(k,x):  # Lot B: 5 lanes between the Lane 3 line and the top of the deck's Lot B block (~100 ft)
    t=(182+5*(x-81)/222) if PLAN in('north_a','north_flip') else 162+5*(x-83)/221   # north_a: the unused bus pull-through (163-187) is folded into the truck lanes
    b=LY('B3',x); w=(t-b)/5; return t-k*w,t-(k+1)*w
NA_X=(95.0,305.0); NB_X=(86.0,303.0)
EDG={'A':NA_edges,'B':NB_edges}; XR={'A':NA_X,'B':NB_X}
EARLY_LOT='B' if FLIP else 'A'; LATE_LOT='A' if FLIP else 'B'
FLIPLATE=[['John Hardin'],['Piqua'],['Fairborn'],['Lebanon'],['Waynesville']]   # Lot A north -> south; Waynesville (box + trailer, no semi) takes the south lane with the hard right turn out
if LOTA_SPLIT=='2': FLIPLATE=[['John Hardin'],['Piqua'],['Fairborn'],['Waynesville']]   # Lebanon -> Lot B lane 2 in the evening
if LOTA_SPLIT=='3': FLIPLATE=[['Piqua'],['Fairborn'],['Lebanon'],['Waynesville']]   # John Hardin -> west end of Lot B lane 5
if LOTA_SPLIT=='4': FLIPLATE=[['John Hardin'],['Piqua'],[],['Fairborn','Lebanon'],['Waynesville']]   # lane 3 (the poles) becomes crew space for the stacked pair
NALAYOUT=[['National Trail','Alter'],['Grant County','Grove City Christian'],['Franklin','Mason County'],['Butler'],['Taylor']]   # east (front) first
NBLAYOUT=[(['Lebanon'] if PLAN=='north_a' else []),['John Hardin'],['Waynesville'],['Piqua'],['Fairborn']]   # north_b: top lane left empty as a buffer to the bus pull-through
PT_Y=175.0   # Lot B bus pull-through centre (deck)
# ---------------- Lot C (common) ----------------
cu=np.array([0.28510647,-0.95849585]); cn=np.array([0.95849585,0.28510647])
CL={1:(1256,1276,321,526),2:(1276,1296,303,512),3:(1296,1316,285,497),4:(1316,1336,267,483),5:(1336,1356,250,469)}   # L5 front on the same line as L1-L4 (Jarrett: Kings forward, rear clear of the bus drop)
CLAYOUT={1:['Madison','West Carrollton'],2:['Colerain'],3:['Brookville'],4:['Carroll'],5:['Kings']}
cpt=lambda s,w:P2(cu*s+cn*w)
C_TIP=(1350,150); C_EXIT=[(1395,-150),(1405,-185),(1430,-225),GATE_D]
# ---------------- bus drops ----------------
BUS_AB=N['Lot A or B Bus Drop Off']; BD0=np.array(N['Lot A or B Drop off point'][0]); BD1=np.array(N['Lot A or B Drop off point'][-1]); bdu=(BD1-BD0)/np.linalg.norm(BD1-BD0)
def ab_drop(b): return P2(BD1-bdu*(22+b*46))
BUS_C=N['Lot C Bus Drop Off Path']; CQ=[BUS_C[4],BUS_C[5]]+[P2(p) for p in N['Lot C Drop Off Spot']]
def along_back(pl,dist):
    acc=0; pts=pl[::-1]
    for i in range(len(pts)-1):
        L=math.dist(pts[i],pts[i+1])
        if acc+L>=dist:
            f=(dist-acc)/L; q=(pts[i][0]+(pts[i+1][0]-pts[i][0])*f,pts[i][1]+(pts[i+1][1]-pts[i][1])*f)
            return q,[P2(p) for p in pts[i+1:][::-1]]+[q]
        acc+=L
    return P2(pl[0]),[P2(pl[0])]
def c_drop(b): return along_back(CQ,22+b*46)
def pt_drop(b): return (round(292.0-b*46,1),PT_Y)   # Lot B pull-through: lead bus to the east end
# ---------------- bus lot: KML v4 outline, 45-degree bays at 15 ft, south row filled first ----------------
_BL=N['Bus Lot']; BL_N=sorted([tuple(p) for p in _BL[3:7]]); BL_S=sorted([tuple(p) for p in _BL[9:13]])
def _iy(pl,x): return interp(pl,x)
def bl_lane(x):
    n,s_=_iy(BL_N,x),_iy(BL_S,x); return (n+s_)/2 if n-s_>=92 else n-12
BAYS_S=[];BAYS_N=[]
for x in np.arange(1138,560,-15.0):
    n,s_=_iy(BL_N,x),_iy(BL_S,x); ly=bl_lane(x)
    if n-s_<58: continue
    BAYS_S.append({'c':(float(x-6),float(ly-28.7)),'aisle':(float(x+8),float(ly)),'free':-1e9,'row':'S'})
    if n-s_>=92: BAYS_N.append({'c':(float(x-6),float(ly+28.7)),'aisle':(float(x+8),float(ly)),'free':-1e9,'row':'N'})
BAYS=BAYS_S+BAYS_N   # south row first (east -> west), then the facing north row
def lot_lane(x_to): return [(float(x),float(bl_lane(x))) for x in np.arange(1150,x_to,-60)]
OVF=[{'c':(1310.0,-1150.0+k*50),'free':-1e9,'ovf':True} for k in range(14)]; OVF_USED=[]
NROW_USED=[]
def buslot_in(t,pre,leave):
    arr=t+plen(pre)/ROAD
    cand=[k for k,b in enumerate(BAYS) if b['free']<=arr]
    if not cand:
        k=[i for i,o in enumerate(OVF) if o['free']<=arr][-1]; o=OVF[k]; o['free']=leave+1.0; OVF_USED.append((arr,leave))
        side=(1355.0,o['c'][1]); path=(pre[:-4] if pre[-4:]==busLotIn else pre)+[GATE_E,(1343,-1250),(1355,-1205),side]
        return [(t,path,ROAD),(t+plen(path)/ROAD,[side,o['c']],250)],{'c':o['c'],'aisle':side,'ovf':True}
    bay=BAYS[cand[0]]; bay['free']=leave+1.0
    if bay['row']=='N': NROW_USED.append(arr)
    legs=[(t,pre+lot_lane(bay['aisle'][0])+[bay['aisle']],ROAD)]
    return legs+[(t+max(0.2,plen(legs[0][1])/ROAD)+0.2,[bay['aisle'],bay['c']],250)],bay
def buslot_out_legs(bb,leave):
    if bb.get('ovf'): return [(leave,[bb['c'],bb['aisle'],(1355,-1205),(1343,-1250),GATE_E]+geb(-1268,404),ROAD)]
    back=[bb['c'],bb['aisle']]; t2=leave+plen(back)/150+0.2
    return [(leave,back,150,'rev'),(t2,[bb['aisle']]+lot_lane(bb['aisle'][0])[::-1]+busLotOut+geb(-1268,404),ROAD)]
def tobus(start,board): return [start,(830,-600),(870,-700)]+[p for p in O['Path From Bus Lot ( shuttle available )'] if p[1]<-700]+[board]
# V1.4 walking routes (North plans)
STANDS_IN=[ENTRANCE,(520,-330),(575,-368),(775,-372),(778,-460),SEAT]          # main (stamp) entrance -> across the north end -> visitor stands
STANDS_TO_GATE=[SEAT,(778,-460),(775,-372),(779,-335),(781,-280),(771,-231),(773,-205),(834,-179)]   # visitor stands -> band entrance gate (NE)
GATE_TO_BUS=[(834,-179),(864,-197),(873,-239),(888,-278),(901,-544),(862,-610),(867,-763),(858,-1246)]   # NE sidewalk -> path down to the bus lot
PS_PATH=N['Prop Staging Path for Next Band']; ENDZONE=(662,-405); FIELD_SPOT=(660,-470)
# ---------------- entities ----------------
entities=[]
def add(kind,name,legs,extra=None,size=None):
    e={'kind':kind,'name':name,'legs':[]}
    for lg in legs:
        t0,pts,spd=lg[0],[P2(p) for p in lg[1]],lg[2]; d={'t0':round(float(t0),3),'t1':round(float(t0+max(0.2,plen(pts)/spd)),3),'pts':pts}
        if len(lg)>3: d['rev']=1
        e['legs'].append(d)
    if size: e['size']=size
    if extra: e.update(extra)
    entities.append(e); return e
def end_t(lg): return lg[0]+max(0.2,plen(lg[1])/lg[2])
BAYPOLYS=[]; info={}; NOTES=[]
def kinds_of(nm):
    b=[x for x in bands if x[0]==nm][0]; return ['semi']*b[7]+['box']*b[8]+['trailer']*b[9]
def veh_len(kinds): return sum(LEN[k] for k in kinds)+5*(len(kinds)-1)
BI={b[0]:i for i,b in enumerate(bands)}; BD={b[0]:b for b in bands}
# early-truck departure queues (90 s apart per exit gate)
early_B=[b[0] for b in bands if b[2] in ('R1','A')]; early_D=[b[0] for b in bands if b[1] in('A','AA') and b[2]=='C']
BUS_GAP=[]   # times late-band buses cross the gap on their way to the Exit Only drop (the early-truck exit stream has to yield)
def _bus_gap_times():
    if PT: return
    for nm,cls,area,ci,*r in bands:
        if area not in('R1','R2','A','A2','B') or cls in('A','AA'): continue
        nbus=r[-1]; arr=arrival(nm,ci)
        for b in range(nbus):
            tb=arr+3+b*0.6; BUS_GAP.append(tb+plen(belvo_e(1529,430)+[(404,385),(402,340),(402,250),(404,165)])/ROAD)
EVE_WAIT={}
DEP={}
DEP_OVR=json.loads(os.environ.get('DEP_OVR','{}'))   # minimum departure per early band, found by the hold check below
def schedule_early():   # one 90-s queue out Gate B from EARLY_OUT; the gap staffer holds a truck while a bus is crossing
    _bus_gap_times(); t=EARLY_OUT
    for nm in early_B:
        n=len(kinds_of(nm)); t=max(t,DEP_OVR.get(nm,t))
        while any(t+0.3-0.6<=g<=t+0.3*(n-1)+1.3 for g in BUS_GAP): t+=0.5
        DEP[nm]=t; t+=1.5
    for k,nm in enumerate(early_D): DEP[nm]=EARLY_OUT+10+1.5*k   # Gate D flagger holds Lot C trucks ~10 min for the early-band bus wave on Gebhart
def truck_out_time(nm):
    i=BI[nm]; cls=BD[nm][1]
    if cls in('A','AA'): return DEP[nm]
    return ready_time(i,cls,nm)+12
# ---- layouts
if SOUTH:
    for (r,side),names in SLAYOUT.items():
        pos=0; te=TEND[(r,side)]
        for nm in names:
            kinds=kinds_of(nm); L=veh_len(kinds)+EXTRA['R'][r]; front=te-pos; rear=front-L
            info[nm]={'area':r,'side':side,'front':front,'rear':rear,'kinds':kinds,'lotpt':rowpt(r,side,rear+EXTRA['R'][r]/2),'label':f"Row {r[1]} {side} (Lane {4+int(r[1])})"}
            k=STRIP[(r,side)]; xr=rowx(r,rear); xf=rowx(r,front)
            BAYPOLYS.append({'name':nm,'style':'truck','pts':[(xr,strip_y(k,xr,1)),(xf,strip_y(k,xf,1)),(xf,strip_y(k,xf,0)),(xr,strip_y(k,xr,0))]})
            pos+=L
else:
    LOTA_WEST=90.0   # west edge of Lot A's paved lanes (lane lines start x 89-97)
    def place(nm,area,lot,k,front,extra,label,evening=False,west=False):
        kinds=kinds_of(nm); L=veh_len(kinds)+extra; rear=front-L; E=EDG[lot]
        rd=min(rear,LOTA_WEST) if (west and lot=='A') else rear   # drawn bay: the west-most band in a Lot A lane gets the whole lane back to the west side
        yc=lambda x,k=k,E=E:sum(E(k,x))/2
        info[nm]={'area':area,'lot':lot,'lane':k,'front':front,'rear':rear,'kinds':kinds,'lotpt':(rear+extra/2,yc(rear+extra/2)),'yc':yc,'label':label}
        BAYPOLYS.append({'name':nm+(' (evening)' if evening else ''),'style':'truck','pts':[(rd,E(k,rd)[1]),(front,E(k,front)[1]),(front,E(k,front)[0]),(rd,E(k,rd)[0])]})
        return L
    for k,names in enumerate(NALAYOUT):   # early bands, east (front) first
        pos=0
        for nm in names: pos+=place(nm,'A',EARLY_LOT,k,XR[EARLY_LOT][1]-pos,EXTRA['A'],f"Lot {EARLY_LOT} lane {k+1}",west=(nm==names[-1]))
    for k,names in enumerate(FLIPLATE if FLIP else NBLAYOUT):   # late bands
        if LOTA_SPLIT=='4' and len(names)==2:   # stacked pair: front (east) first, each half the lane long, bay widened north over lane 3
            half=(XR[LATE_LOT][1]-LOTA_WEST)/2; pos=0
            for j,nm in enumerate(names):
                pos+=place(nm,'B',LATE_LOT,k,XR[LATE_LOT][1]-pos,half-LEN['semi'],f"Lot {LATE_LOT} lane {k+1}, {'east (front)' if j==0 else 'west (back)'} end",west=(j==1))
                E=EDG[LATE_LOT]; bp=BAYPOLYS[-1]['pts']; xr,xf=bp[0][0],bp[1][0]
                BAYPOLYS[-1]['pts']=[(xr,E(k,xr)[1]),(xf,E(k,xf)[1]),(xf,E(k-1,xf)[0]),(xr,E(k-1,xr)[0])]
                I=info[nm]; lx=I['lotpt'][0]; I['lotpt']=(lx,sum(E(k-1,lx))/2)   # crew gathers on the north (lane 3) side, off the drive strip
            continue
        for nm in names: place(nm,'B',LATE_LOT,k,XR[LATE_LOT][1],EXTRA['B'],f"Lot {LATE_LOT} lane {k+1}",west=True)
    if LOTA_SPLIT=='3':   # behind Taylor in Lot B lane 5: semi nose 2 ft off Taylor's bay, whatever is left to the lane's west end is crew space
        fr=info['Taylor']['rear']-2; place('John Hardin','B','B',4,fr,fr-XR['B'][0]-LEN['semi'],"Lot B lane 5 (west end, behind Taylor)")
    # evening swap: Olentangy (and Lebanon in north_b) take an early-band lane once it empties; flipped plan: the north bay of Lot B
    schedule_early()
    lane_free=[max(truck_out_time(nm) for nm in names)+2.0 for names in NALAYOUT]
    used=set()
    for nm in A2BANDS:
        arr=arrival(nm,BD[nm][3])
        k=({'Lebanon':1}.get(nm,1 if PTC else 0)) if FLIP else min((l for l in range(5) if l not in used),key=lambda l:lane_free[l]); used.add(k)
        place(nm,'A2',EARLY_LOT,k,XR[EARLY_LOT][1],EXTRA['A2'],f"Lot {EARLY_LOT} lane {k+1} (after {fm(lane_free[k])})",evening=True)
        wait=max(0.0,lane_free[k]-arr); info[nm]['wait']=wait; info[nm]['lane_free']=lane_free[k]
        NOTES.append(f"{nm} trucks arrive {fm(arr)}, Lot {EARLY_LOT} lane {k+1} clear {fm(lane_free[k])}: wait {wait:.0f} min"); EVE_WAIT[nm]=wait
    BUS_GAP.clear(); schedule_early()
if SOUTH: schedule_early()
LOTC_ANG=os.environ.get('LOTC_ANG','1')=='1'   # Lot C layout (live Oct 21; LOTC_ANG=0 = the old straight lanes) (Jarrett + last year's crew): angled bays parallel to the south edge,
# Madison on the south edge, filled south -> north in arrival order. Trucks come down the east side and curve into the bay in one motion
# (no backing), nose at the bus lane; they leave forward into the bus lane and out the south exit. Crews work out the back, to the grass.
if LOTC_ANG:
    from shapely.geometry import Polygon, LineString
    _LC=[np.array(p,float) for p in O['Lot C']]; _lot=Polygon([tuple(p) for p in _LC])
    _N0,_S0,_SE,_NE=_LC[5],_LC[0],_LC[1],_LC[2]
    ANG_sw=(_S0-_N0)/np.linalg.norm(_S0-_N0); ANG_in=np.array([-ANG_sw[1],ANG_sw[0]])
    if ANG_in@(np.array(_lot.centroid.coords[0])-_N0)<0: ANG_in=-ANG_in
    ANG_dB=(_SE-_S0)/np.linalg.norm(_SE-_S0); ANG_pp=np.array([-ANG_dB[1],ANG_dB[0]])
    if ANG_pp@(-ANG_sw)<0: ANG_pp=-ANG_pp
    ANG_W=27.4; ANG_LANE=28.0
    _busline=LineString([tuple(_N0+ANG_in*ANG_LANE-ANG_sw*60),tuple(_S0+ANG_in*ANG_LANE+ANG_sw*60)])
    ANG_ne=(_SE-_NE)/np.linalg.norm(_SE-_NE); ANG_nein=np.array([-ANG_ne[1],ANG_ne[0]])
    if ANG_nein@(np.array(_lot.centroid.coords[0])-_NE)<0: ANG_nein=-ANG_nein
    def ang_east(y): # point on the east-side drive (12 ft in from the east edge) at height y
        t=(y-_NE[1])/(_SE[1]-_NE[1]); return P2(_NE+(_SE-_NE)*t+ANG_nein*12)
    ANG_BUS=lambda t: P2(_N0+ANG_sw*t+ANG_in*14)   # centre of the bus lane, t ft along the west curb from its north end
    ANG_ORDER=['Madison','Colerain','West Carrollton','Brookville','Carroll','Kings']   # south -> north = arrival order
    for k,nm in enumerate(ANG_ORDER):
        a0=_S0+ANG_pp*(k*ANG_W); a1=_S0+ANG_pp*((k+1)*ANG_W); mid=(a0+a1)/2
        nose=np.array(LineString([tuple(mid-ANG_dB*400),tuple(mid+ANG_dB*400)]).intersection(_busline).coords[0])
        grass=np.array(LineString([tuple(nose),tuple(nose+ANG_dB*400)]).intersection(_lot.exterior).coords[-1])
        depth=float(np.linalg.norm(grass-nose)); kinds=kinds_of(nm); vl=max(LEN[x] for x in kinds)
        strip=Polygon([tuple(a0-ANG_dB*400),tuple(a0+ANG_dB*400),tuple(a1+ANG_dB*400),tuple(a1-ANG_dB*400)]).intersection(_lot)
        lane=Polygon([tuple(_N0-ANG_sw*80),tuple(_S0+ANG_sw*80),tuple(_S0+ANG_sw*80+ANG_in*ANG_LANE),tuple(_N0-ANG_sw*80+ANG_in*ANG_LANE)])
        bp=strip.difference(lane); bp=max(bp.geoms,key=lambda g:g.area) if hasattr(bp,'geoms') else bp
        info[nm]={'area':'C','ang':k,'nose':P2(nose),'grass':P2(grass),'depth':depth,'kinds':kinds,'room':depth-2-vl,
                  'lotpt':P2(nose+ANG_dB*(vl+2+min(20,(depth-vl)/2))),'label':f"Lot C bay {k+1}" + (', south end' if k==0 else ', north end' if k==5 else '')}
        BAYPOLYS.append({'name':f'C{k+1} {nm}','style':'truck','pts':[P2(q) for q in list(bp.exterior.coords)[:-1]]})
for k,names in ({} if LOTC_ANG else CLAYOUT).items():
    w0,w1,s0,s1=CL[k]; front=s1
    for nm in names:
        kinds=kinds_of(nm); cls=BD[nm][1]; L=veh_len(kinds)+(EXTRA['C_early'] if cls in('A','AA') else EXTRA['C_late'])
        info[nm]={'area':'C','lane':k,'front':front,'rear':front-L,'kinds':kinds,'w':(w0+w1)/2,'lotpt':cpt(front-L+25,(w0+w1)/2),'label':f"Lot C L{k}"}
        BAYPOLYS.append({'name':f'C{k} {nm}','style':'truck','pts':[cpt(front,w0),cpt(front,w1),cpt(front-L,w1),cpt(front-L,w0)]}); front-=L
LWL=[laneSpt(850),laneSpt(900),laneSpt(950),laneSpt(1000),(1071.0,-170.0),(1247.0,-216.0),(1340.0,-232.0),(1398.0,-236.0)]
def along(pl,d):
    acc=0
    for a,b in zip(pl,pl[1:]):
        L=math.dist(a,b)
        if acc+L>=d: f=(d-acc)/L; return (a[0]+(b[0]-a[0])*f,a[1]+(b[1]-a[1])*f),math.atan2(b[1]-a[1],b[0]-a[0])
        acc+=L
    return P2(pl[-1]),0.0
_E=sum(math.dist(a,b) for a,b in zip(LWL,LWL[1:]))-12
LWD=[_E-188,_E-76]+[_E-254-46*(5-b) for b in range(6)]
LWPOS={'d':LWD,'semi':[along(LWL,LWD[0]),along(LWL,LWD[1])],'bus':[along(LWL,d) for d in LWD[2:]]}
info['Lakota West']={'area':'L','lotpt':P2(np.array(along(LWL,LWD[0]-44)[0])+np.array([0,14])),'kinds':['semi','semi'],'label':'Lane (Gate D)'}
# ---------------- vehicles ----------------
BUSREQ=[]
def lotA_out(y): return [(312,y),(330,y),(330,205),(330,186),(362,170),(392,156)]+GB_OUT+belvo_e(430,1529)
def lotB_out(y): return [(315,y),(345,y),(372,140),(395,152)]+GB_OUT+belvo_e(430,1529)
def no_uturns(pts, cos_max=-0.85):
    """drop path vertices where the walk doubles back on itself (joining a KML path behind the current point, overshooting the
    warm-up centre): a->b->c with a U-turn at b becomes a->c. Repeats until none are left; endpoints are kept."""
    pts=list(pts)
    while True:
        for i in range(1,len(pts)-1):
            a,b,c=pts[i-1],pts[i],pts[i+1]; v1=(b[0]-a[0],b[1]-a[1]); v2=(c[0]-b[0],c[1]-b[1]); n1=math.hypot(*v1); n2=math.hypot(*v2)
            if n1>=3 and n2>=3 and (v1[0]*v2[0]+v1[1]*v2[1])/(n1*n2)<cos_max: del pts[i]; break
        else: return pts
for i,(nm,cls,area,ci,wu,wus,perf,ns,nb,nt,nbus) in enumerate(bands):
    I=info[nm]; arr=arrival(nm,ci)+I.get('wait',0.0); dep=truck_out_time(nm); I['arr']=arr; I['dep']=dep
    if area in('R1','R2'):
        r,side=area,I['side']; pos=I['front']
        for j,k in enumerate(I['kinds']):
            L=LEN[k]; park=rowpt(r,side,pos-L/2); pos-=L+5; y0=rowpt(r,side,-12)
            out=[park,rowpt(r,side,TEND[(r,side)]+8),ROW_EXIT[r]]+(drive_up if r=='R1' else [(558,-104)]+drive_up)+belvo_e(430,1529)
            add('truck',f'{nm} {k}',[(arr+j*0.4,belvo_in_A+[GATE_A,(70,330),(70,y0[1]+8),y0,park],LOT),(dep+j*0.3,out,LOT)],extra={'vkind':k,'band':nm})
    elif area in('A','A2','B'):
        pos=I['front']; yc=I['yc']
        for j,k in enumerate(I['kinds']):
            L=LEN[k]; x=pos-L/2; park=(x,yc(x)); pos-=L+5; x0=XR[I['lot']][0]
            out=[park,(I['front']+6,yc(I['front']))]+(lotA_out(yc(310)) if I['lot']=='A' else lotB_out(yc(310)))
            add('truck',f'{nm} {k}',[(arr+j*0.4,belvo_in_A+[GATE_A,(70,330),(70,yc(x0)),(x0-4,yc(x0)),park],LOT),(dep+j*0.3,out,LOT)],extra={'vkind':k,'band':nm})
    elif area=='C' and LOTC_ANG:   # down the east side, one curve into the bay, nose at the bus lane; out forward through the bus lane
        nose=np.array(I['nose']); nv=len(I['kinds'])
        for j,k in enumerate(I['kinds']):
            L=LEN[k]; off=((j+0.5)/nv-0.5)*ANG_W*0.9 if nv>1 else 0.0
            park=P2(nose+ANG_dB*(2+L/2)+ANG_pp*off); tail_in=P2(nose+ANG_dB*(I['depth']-6)+ANG_pp*off)
            ent=ang_east(I['grass'][1]+40); cur=P2(np.array(tail_in)+ANG_pp*10+ANG_dB*2)
            inn=belvo_e(1529,1185)+lotC_in+[C_TIP,ang_east(120),ent,cur,tail_in,park]
            # out: forward into the bus lane, a gentle left, south along the lane to the exit (skip lane points already behind us)
            busl=nose-ANG_dB*12; tb=float((busl-_N0)@ANG_sw); lanepts=[ANG_BUS(t) for t in (tb+30,tb+60,tb+90) if t<=232]
            out=[park,P2(busl),P2(busl-ANG_dB*4+ANG_sw*14)]+lanepts+[(1362,-192),(1395,-208),(1430,-225),GATE_D]+geb(-240,404)
            add('truck',f'{nm} {k}',[(arr+j*0.4,inn,LOT),(dep+j*0.3,out,LOT)],extra={'vkind':k,'band':nm})
    elif area=='C':
        w=I['w']; pos=I['front']
        for j,k in enumerate(I['kinds']):
            L=LEN[k]; park=cpt(pos-L/2,w); pos-=L+5
            add('truck',f'{nm} {k}',[(arr+j*0.4,belvo_e(1529,1185)+lotC_in+[C_TIP,cpt(CL[I['lane']][2]-8,w),park],LOT),(dep+j*0.3,[park,cpt(CL[I['lane']][3]+12,w)]+C_EXIT+geb(-240,404),LOT)],extra={'vkind':k,'band':nm})
    else:
        for j,(c,hd) in enumerate(LWPOS['semi']):
            park=c; app=[along(LWL,LWD[j]+60)[0],along(LWL,LWD[j]+25)[0]]
            out=[park,P2(np.array(park)+np.array([-40,8]))]+[laneSpt(xx) for xx in (820,760,700,640)]+[(606,-232),(597,-227),(573,-188),(558,-104)]+drive_up+belvo_e(430,1529)
            add('truck',f'{nm} semi {j+1}',[(arr+j*0.5,geb(404,-240)+[GATE_D,(1480,laneC(1480)),(1400,laneC(1400))]+app+[park],LANE10),(dep+j*1.5,out,LANE10)],extra={'vkind':'semi','band':nm})
    # ---- buses
    tb0=arrival(nm,ci)+3; I['drop']=[]   # buses drop on time even if (North) the trucks are held for a lane
    for b in range(nbus):
        tb=tb0+b*0.6; leave=ready_time(i,cls,nm)+14+b*0.4
        if area in('R1','R2','A','A2','B') and not PT:   # Exit Only row drop in front of Warm Up A/B
            drop=ab_drop(b); l1=(tb,belvo_e(1529,430)+[(404,385),(402,340),(402,250),(404,165),(466,66)]+[P2(BD0),drop],ROAD)
            t1=end_t(l1)+3; pre=[drop,P2(BD1)]+BUS_AB[4:]+belvo_e(800,1529)+geb(404,-1268)+busLotIn
        elif area in('A','A2','B'):    # north_b: Lot B bus pull-through (deck) — Gate A, west lane, east along the pull-through, out the egress wedge -> Gate B
            drop=pt_drop(b); l1=(tb,belvo_in_A+[GATE_A,(70,330),(70,PT_Y),(84,PT_Y),drop],LOT)
            t1=end_t(l1)+3; pre=[drop,(320,PT_Y),(372,165),(395,152)]+GB_OUT+belvo_e(430,1529)+geb(404,-1268)+busLotIn
        elif nm=='Lakota West':
            drop=LWPOS['bus'][b][0]; app=[laneNpt(1300),laneNpt(drop[0]+70),along(LWL,LWD[2+b]+25)[0]]
            l1=(tb,geb(404,-240)+[GATE_D,(1480,laneC(1480)),(1400,laneC(1400))]+app+[drop],LANE10)
            I['drop'].append(drop); I.setdefault('drop_t',[]).append(end_t(l1)); I['board']=LWPOS['bus'][0][0]
            out=[drop,P2(np.array(drop)+np.array([0,14]))]+[laneNpt(xx) for xx in (820,760,700,640)]+[(606,-232),(597,-227),(573,-188),(558,-104)]+drive_up+belvo_e(430,1529)
            add('bus',f'{nm} bus {b+1}',[l1,(ready_time(i,cls,nm)+4+b*0.5,out,LANE10)],extra={'band':nm}); continue
        else:
            drop,approach=c_drop(b); l1=(tb,belvo_e(1529,1185)+BUS_C[:4]+approach,LOT)
            t1=end_t(l1)+3; pre=[drop,CQ[-1],(1350,-178),(1392,-198),(1432,-228),GATE_D]+geb(-242,-1268)+busLotIn
        I['drop'].append(drop); I.setdefault('drop_t',[]).append(end_t(l1))
        BUSREQ.append((t1+plen(pre)/ROAD,t1,pre,leave,l1,nm,b))
for arr_lot,t1,pre,leave,l1,nm,b in sorted(BUSREQ,key=lambda r:r[0]):
    l2,bb=buslot_in(t1,pre,leave); info[nm]['board']=bb['c']
    add('bus',f'{nm} bus {b+1}',[l1]+l2+buslot_out_legs(bb,leave),extra={'band':nm})
# ---------------- bands walking ----------------
NEXIT_A=N['Exit Path back to Lot A - North Lot Plan']   # (765,-205) ... (76,-162),(71,290)
NEXIT_B=N['Exit Path Back to Lot B - North Lot Plan']   # (765,-207) ... (79,-160),(70,90)
def north_back(nm):   # field exit -> prior crew's exit path west along the stadium side, up the west lane -> the band's lane
    I=info[nm]; base=NEXIT_A if I['lot']=='A' else NEXIT_B; yl=I['yc'](I['lotpt'][0]); x0=XR[I['lot']][0]
    return [p for p in base if p[1]<0]+[(72,yl),(x0-2,yl),I['lotpt']]
def north_to_wu(nm,wu):   # lane -> east end -> deck paths to Warm Up A/B (they cross the Gate B drive at the gap)
    I=info[nm]; yl=I['yc'](I['lotpt'][0])
    if I['lot']=='A': base=[(316,yl),(319,156),(455,189),(515,190)]
    else:              base=[(300,yl),(326,153),(460,187),(514,190)]
    return [I['lotpt']]+base+([(515,264)] if wu=='A' else [(653,249),(652,291)])+[WU[wu]]
for i,(nm,cls,area,ci,wu,wus,perf,ns,nb,nt,nbus) in enumerate(bands):
    I=info[nm]; lotpt=I['lotpt']; students=STUD[cls]; size=max(6,int(14*ns+8*nb+5*nt+(nbus*45)/40)); legs=[]
    if area in('R1','R2'):
        r=area; x=lotpt[0]; my=WALKB[r](525); mouth=(drive_x(my)-13,my); out=[lotpt,(x,WALKB[r](x)),(500,WALKB[r](500)),mouth]
        link=link_down(my)
        walk_in=[I['drop'][0],to_sidewalk(I['drop'][0])]+SW[1:]+link+out[::-1]
        toWU=out+link[::-1]+SW[1:][::-1]+[(624,156),(609,187),WU[wu]]
        back=EX2[1:]+[(597,-200),(582,-166)]+link_up(my)+out[::-1]
        tostands=out+[(581,-175),(617,-211),(728,-213),(773,-205),(800,-300),(840,-400),SEAT]
        toStage=out+[(581,-175),(617,-211),(728,-213),(773,-198),(779,-335),(682,-340),(671,-316)]
    elif area in('A','A2','B'):
        wuL=north_to_wu(nm,wu); toWU=wuL
        if PT:
            yl=I['yc'](lotpt[0]); drop=I['drop'][0]
            if I['lot']=='A': walk_in=[drop,((drop[0],PT_Y-8) if PLAN=='north_b' else (318,PT_Y)),(330,186),(330,205),(316,yl),lotpt]   # flipped: east along the pull-through, then up into Lot A
            else: walk_in=[drop,(lotpt[0],PT_Y-10),lotpt]
        else:
            drop=I['drop'][0]; k190=[j for j,q in enumerate(wuL) if q in((515,190),(514,190))][0]
            walk_in=[drop,(520,150)]+wuL[:k190+1][::-1]   # up the sidewalk, west across the drive north of the gap, into the lane
        nb=north_back(nm); back=EX1[1:-1]+[p for p in nb if p[0]<=413]   # band leaves by the SOUTH gate (Option 1), joins the stadium-side exit path at x~412; props go back out the north side
        tostands=north_back(nm)[::-1]+[(773,-205),(800,-300),(840,-400),SEAT]
        toStage=north_back(nm)[::-1]+[(773,-198),(779,-335),(682,-340),(671,-316)]
        if NORTH:   # V1.4: students go in the MAIN (stamp) entrance by concessions, then across the north end to the visitor stands
            nbr=nb[::-1]; k=max(j for j,q in enumerate(nbr) if abs(q[0]-412)<2 and abs(q[1]+209)<3)
            tostands=nbr[:k+1]+[(487,-212)]+STANDS_IN
            truck_side=nbr+[(773,-205)]   # trucks -> the stadium-side path -> band entrance gate area
    elif area=='C':
        if LOTC_ANG:   # students go out the back of the bay to the east side and walk up it (north) or down it (south)
            north_end=ang_east(lotpt[1]+12); south_end=ang_east(-95)
            walk_in=[I['drop'][0],I['nose'],lotpt]
        else:
            w=I['w']; north_end=cpt(CL[I['lane']][2]-8,w); south_end=cpt(CL[I['lane']][3]+10,w)
            walk_in=[I['drop'][0],cpt(float(np.dot(cu,I['drop'][0])),1256),lotpt]
        toWU=[lotpt,north_end]+([ang_east(120)] if LOTC_ANG else [])+[C_TIP]+O['Lot C path to Warmup C']+[WU['C']]
        back=EX2[1:]+[(834,-179),(913,-154),(1062,-154),(1300,-200),(1385,-160),south_end,lotpt]
        tostands=[lotpt,south_end,(1385,-160),(1300,-200),(1062,-154),(913,-154),(834,-179),(800,-300),(840,-400),SEAT]
        toStage=tostands[:-3]+[(800,-300),(812,-345),(820,-395)]
        if NORTH:
            east=[lotpt,south_end,(1385,-160),(1300,-200),(1062,-154),(913,-154),(834,-179)]
            tostands=east+[(773,-205),(602,-213),(487,-212)]+STANDS_IN; toStage=east+PS_PATH[1:]; truck_side=east
    else:
        walk_in=[I['drop'][0],lotpt]
        toWU=[lotpt,(1340,-205),(1385,-160),(1395,-120)]+O['Lot C path to Warmup C']+[WU['C']]
        back=EX2[1:]+[(834,-179),(913,-154),(1062,-154),lotpt]
        tostands=[lotpt,(1062,-154),(913,-154),(834,-179),(800,-300),(840,-400),SEAT]
        toStage=tostands[:-3]+[(800,-300),(812,-345),(820,-395)]
        if NORTH:
            east=[lotpt,(1062,-154),(913,-154),(834,-179)]
            tostands=east+[(773,-205),(602,-213),(487,-212)]+STANDS_IN; toStage=east+PS_PATH[1:]; truck_side=east
    toWU=no_uturns(toWU)   # Oct 20: Lot C bands no longer walk north past the path start and back; Warm-up B/C no overshoot
    toField=([WU['C'],(1023,284),(787,278),(624,156)]+PW[1:] if wu=='C' else [WU[wu]]+PW)+ENT
    if NORTH and wu=='C' and os.environ.get('LOTC_EAST'):   # experiment: Warm-up C -> back through Lot C -> stadium-side sidewalk -> band entrance gate
        toField=[WU['C']]+O['Lot C path to Warmup C'][::-1]+[(1395,-20),(1395,-150),(1300,-200),(1062,-154),(913,-154),(834,-179),(773,-205)]+ENT
    legs.append((max(I['drop_t'])+0.5,walk_in,WALK))
    if nm=='Lakota West':
        exh=[lotpt]+[laneNpt(x) for x in (1150,1062,992,913,834)]+[(773,-205)]+ENT
        legs+=[(T(16,2),exh,WALK),(T(16,14),ONF,WALK),(T(16,25),[ONF[-1]]+EX2[1:]+[(834,-179),(913,-154),(1062,-154),lotpt],WALK)]
    t_wu=wus-max(5,plen(toWU)/WALK); t_fld=min(perf-20,perf-10-plen(toField)/WALK)   # official walk-to-warm-up / walk-to-stadium times
    legs.append((t_wu,toWU,WALK))
    legs.append((t_fld,toField,WALK))
    legs.append((perf-1,ONF,WALK))
    legs.append((perf+10,[ONF[-1]]+back,WALK))
    t_back=perf+10+plen([ONF[-1]]+back)/WALK
    legs.append((t_back+15,tostands,WALK))
    pick=ready_time(i,cls,nm)
    if NORTH:   # after awards: out the band entrance gate (north-east) or the main gate; bus-lot bands take the path down to the bus lot
        if nm=='Lakota West': legs.append((pick-27,STANDS_TO_GATE+truck_side[::-1][1:],WALK)); legs.append((pick,[lotpt,I['board']],WALK))
        elif nm in LAST3:     legs.append((pick-27,tostands[::-1],WALK)); legs.append((pick-3,truck_side+GATE_TO_BUS+[I['board']],WALK))
        else:                 legs.append((pick-2,STANDS_TO_GATE+GATE_TO_BUS+[I['board']],WALK))
    elif nm=='Lakota West': legs.append((pick-27,tostands[::-1],WALK)); legs.append((pick,[lotpt,I['board']],WALK))
    elif nm in LAST3:     legs.append((pick-27,tostands[::-1],WALK)); legs.append((pick-3,tostands[:-1]+tobus(SEAT,I['board']),WALK))
    else:                 legs.append((pick-2,tobus(SEAT,I['board']),WALK))
    legs.sort(key=lambda l:l[0])
    TL=[('trucks_arrive',I['arr'],'Trucks arrive (Gate A)' if area in('A','A2','B') else 'Trucks arrive'),('buses_drop',min(I['drop_t']),'Buses drop off'),
        ('leave_for_wu',t_wu,f'Leave trucks for Warm-up {wu}'),('wu_start',wus,f'Warm-up {wu} starts'),('leave_for_field',t_fld,'Warm-up ends: leave for the field'),
        ('checkin',ci,'Check in by'),('dm_report',T(16,15) if cls in('A','AA') else T(20,45),'Drum majors report to the flag pole'),('water',perf-15,'Water'),('at_gate',perf-10,'At the gate'),('perform',perf,'Perform'),('back_to_trucks',perf+10,'Off the field: back to trucks'),('to_stands',t_back+15,'Walk to the stands'),
        ('awards',AWARDS1 if cls in('A','AA') else AWARDS2,'Awards'),('to_buses',pick-(27 if nm in LAST3 else 2),'Leave for the buses' if nm not in LAST3 else 'Back to trucks, then buses'),
        ('trucks_leave',I['dep'],'Trucks leave')]
    if nm=='Lakota West': TL.append(('exhibition',T(16,15),'Exhibition performance'))
    add('band',nm,legs,size=size,extra={'students':students,'cls':cls,'timeline':[{'key':k,'t':round(float(t),2),'label':l} for k,t,l in sorted(TL,key=lambda x:x[1])]})
    stage=toStage[-1]; field_in=[stage,(648,-320),(642,-374),(660,-470)] if stage==(671,-316) else [stage,(790,-420),(712,-470)]
    props_out=field_in[::-1]+toStage[::-1][1:]
    psize={'A':8,'AA':9,'AAA':11,'AAAA':13,'AAAAA':15}[cls]
    if NORTH:   # V1.4 (Jarrett): Prop Staging 1 only; props move into the north end zone when the band arrives (frees staging for the next band),
                # go on with the band at perform, and leave by Band Exit Option 2 (east sideline, out the band entrance gate) back to the trucks
        tail=north_back(nm) if area in('A','A2','B') else back[len(EX2)-1:]
        props_out=[FIELD_SPOT]+EX2+tail
        add('props',f'{nm} props',[(perf-16-plen(toStage)/150,toStage,150),(perf-4,[stage,(650,-335),(655,-382),ENDZONE],150),(perf-1,[ENDZONE,FIELD_SPOT],150),
            (perf+12,props_out,150)],size=psize,extra={'band':nm,'cls':cls})
    else:
        add('props',f'{nm} props',[(perf-16-plen(toStage)/150,toStage,150),(perf-1,field_in,150),(perf+12,props_out,150)],size=psize,extra={'band':nm,'cls':cls})
# Oct 20 (Jarrett): Miamisburg (host) runs the whole cycle from the band room (Volunteer Check In, just outside it): dress and get instruments
# there, walk west around the school to Warm-up A, perform, back to the band room. Official: check-in 6:25, warm-up 7:25 (A), perform 8:30.
# Props come straight out of the barn at the field's south-west corner (not modelled). Miamisburg is the evening EXHIBITION (not competing;
# judges' critique only), so no drum-major step for them.
HOST='Miamisburg'; H_CI,H_WUS,H_PERF=T(18,25),T(19,25),T(20,30)
BANDROOM=tuple(np.mean(np.array(N['Volunteer Check In']),axis=0)) if 'Volunteer Check In' in N else (784,-160)
_sw=[tuple(q) for q in N['Main Sidewalk Around School']]
h_toWU=no_uturns([BANDROOM]+_sw[:_sw.index(next(q for q in _sw if abs(q[0]-499)<2 and abs(q[1]-66)<2))+1]+[(624,156),(609,187),WU['A']])
h_toField=[WU['A']]+PW+ENT
h_back=[ONF[-1]]+EX2[1:]+[BANDROOM]
h_twu=H_WUS-max(5,plen(h_toWU)/WALK); h_tfld=min(H_PERF-20,H_PERF-10-plen(h_toField)/WALK); h_tback=H_PERF+10+plen(h_back)/WALK
add('band',HOST,[(H_CI-1,[BANDROOM,BANDROOM],WALK),(h_twu,h_toWU,WALK),(h_tfld,h_toField,WALK),(H_PERF-1,ONF,WALK),(H_PERF+10,h_back,WALK)],size=16,
    extra={'students':150,'cls':'AAAAA','host':True,'timeline':[{'key':k,'t':round(float(t),2),'label':l} for k,t,l in sorted([
      ('checkin',H_CI,'Check in at the band room'),('leave_for_wu',h_twu,'Leave the band room for Warm-up A'),('wu_start',H_WUS,'Warm-up A starts'),
      ('leave_for_field',h_tfld,'Warm-up ends: leave for the field'),('water',H_PERF-15,'Water'),('at_gate',H_PERF-10,'At the gate'),('perform',H_PERF,'Perform'),
      ('back_to_trucks',H_PERF+10,'Off the field: back to the band room'),('to_stands',h_tback+10,'Free time until awards'),('awards',AWARDS2,'Awards (3A-5A), then your judges\' critique')],key=lambda x:x[1])]})
# =====================================================================================================
# SPECTATOR CARS
# =====================================================================================================
ROW1_OPEN=max(DEP[nm] for nm in early_B)+2.5 if (SOUTH or FLIP) else None   # flipped North: the Lot B block (minus its north bay and B2 N) opens when the early trucks are out
def side_stalls(key,side,n,keep=None):   # stall centres beside a KML lane line; side N/S (horizontal) or W/E (vertical)
    p=N[NM[key]]; a=np.array(p[0],float); b=np.array(p[-1],float); d=b-a; L=np.linalg.norm(d); u=d/L; nrm=np.array([-u[1],u[0]])
    if side in('N','S'): sg=1 if (side=='N')==(nrm[1]>0) else -1
    else: sg=1 if (side=='E')==(nrm[0]>0) else -1
    out=[P2(a+u*L*(i+0.5)/n+nrm*sg*9) for i in range(n)]
    if keep: out=sorted(out,key=lambda q:-q[1])[:keep]
    return out
# aisles: y(x) functions and the stall rows that face them
def aisle_between(up,dn,up_has=True,dn_has=True): return lambda x:((LY(up,x)-(18 if up_has else 0))+(LY(dn,x)+(18 if dn_has else 0)))/2
AIS={'aA1':aisle_between('A1','A2'),'aA2':aisle_between('A2','A3'),
     'aB1':aisle_between('B1','B2'),'aB2':aisle_between('B2','B3'),'aB3':aisle_between('B3','B4'),'aB4':aisle_between('B4','B5'),'aB5':aisle_between('B5','B6'),
     'aB6':lambda x:((LY('B6',x)-18)+((LY('B7',x) if x<330 else LY('B8',x))+18))/2,'aB7':lambda x:LY('B8',x)-30}
STALLROWS=[  # (id, KML key, side, count, aisle, kind, plans)
 ('A1S','A1','S',26,'aA1','reg','S'),('A2N','A2','N',23,'aA1','reg','S'),('A2S','A2','S',23,'aA2','reg','S'),('A3N','A3','N',24,'aA2','reg','S'),('A4W','A4','W',14,'vA','reg','S'),
 ('B1S','B1','S',24,'aB1','reg','S'),('B2N','B2','N',31,'aB1','reg','S'),('B2S','B2','S',33,'aB2','reg','S'),('B3N','B3','N',32,'aB2','reg','S'),
 ('B3S','B3','S',33,'aB3','reg','SN'),('B4N','B4','N',35,'aB3','reg','SN'),('B4S','B4','S',37,'aB4','reg','SN'),
 ('B5N','B5','N',47,'aB4','eve','S'),('B5N_','B5','N',47,'aB4','reg','N'),('B5S','B5','S',48,'aB5','eve2','S'),('B5S_','B5','S',48,'aB5','reg','N'),
 ('B6N','B6','N',51,'aB5','reg','N'),('B6S','B6','S',51,'aB6','reg','N'),
 ('B7N','B7','N',26,'aB6','reg','N'),('B7Nr','B7','N',26,'aB6','hcres','S'),
 ('B8N','B8','N',23,'aB6','hc','SN'),('B8S','B8','S',17,'aB7','hc','SN'),
 ('B10aN','B10a','N',4,'aB7','hc','N'),('B10bN','B10b','N',8,'aB7','hc','N'),   # Oct 19 KML: 12 more handicap at the south end, facing the Lane 8 S aisle
 ('B2S_','B2','S',33,'aB2','eve','F'),('B3N_','B3','N',32,'aB2','eve','F'),
 ('B9E','B9','E',26,'wl','reg','N'),('B9E12','B9','E',12,'wl','reg','S')]
EAST_HC_X=sorted(q[0] for q in side_stalls('B5','N',47))[-22]
LATE=[tuple(p) for p in N.get('Late Show Optional Entrance to Parking',[])]; LATE_X0,LATE_X1=348.0,368.0   # lane between the cone line (x~349) and x~368
T_SW=None
if PT and FLIP:   # pull-through is buses-only until the last drop has cleared it and the Lot B block has opened
    _ptb=[e['legs'][1]['t0'] for e in entities if e['kind']=='bus' and len(e['legs'])>1 and abs(e['legs'][0]['pts'][-1][1]-PT_Y)<0.5]
    T_SW=round(max([ROW1_OPEN]+[t+1.0 for t in _ptb]),2)   # the 22 east-most Lane 5 N stalls
STALLS=[]
for rid,key,side,n,ais,kind,plans in STALLROWS:
    if not ((('S' if SOUTH else 'N') in plans) or (FLIP and 'F' in plans)): continue
    if kind=='eve2' and not V2: continue
    pts=side_stalls(key,side,26 if rid=='B9E12' else n,keep=12 if rid=='B9E12' else None)
    opens=ROW1_OPEN if kind in('eve','eve2') else -1e9
    if PTC and rid=='B2S_': pts=sorted(pts,key=lambda q:q[0])[:-2]
    if V1X and rid=='B2S_': pts=[q for q in pts if not (LATE_X0<=q[0]<=LATE_X1)]   # the 2 Lane 2 S stalls under the coned late-show entrance   # the 2 east-most Lane 2 S stalls coned for the cut-through (Lane 2 N is closed anyway)
    for q in pts:
        k_=('hc' if kind in('hc',) else 'hcres' if kind=='hcres' else 'reg')
        if HCM and rid=='B5N' and q[0]>=EAST_HC_X: k_='hc'   # evening handicap moves to the east end of Lane 5 N once Row 1 clears
        STALLS.append({'p':q,'row':rid+('hc' if (HCM and rid=='B5N' and q[0]>=EAST_HC_X) else ''),'aisle':ais,'kind':k_,'opens':opens,'free':-1e9,'lot':'A' if key[0]=='A' else 'B','pt':PTC and rid in('B2S_','B3N_')})
# routes
WLX=70.0
def aisle_y(ais,x): return AIS[ais](x)
def mouth_open(ais):
    if SOUTH: return ais=='aB1'                       # South: the drive is coned at the sign; only Lane 1's aisle (at the gap) opens to it
    return ais in ('aB2','aB3','aB4','aB5','aB6','aB7')    # North: the normal Lot B flow, every spectator aisle off the drive
def stall_access(s):   # aisle point in front of the stall, and the in-lot path from a lot entry node to it: returns (entry_kind, path)
    x,y=s['p']; a=s['aisle']
    if a=='wl':
        if NORTH:   # Lane 9 column: down the drive, west along the Lane 4 aisle, then the west lane
            my=aisle_y('aB4',500); return 'mouth',[(drive_x(my)-14,my),(88,aisle_y('aB4',88)),(WLX,aisle_y('aB4',88)),(WLX,y),(WLX+2,y)]
        return 'wl',[(WLX,y),(WLX+2,y)]
    if a=='vA':  return 'wl',[(WLX,aisle_y('aA1',88)),(88,aisle_y('aA1',88)),(322,aisle_y('aA1',322)),(322,y)]
    if a=='aB7': ap=(x,aisle_y('aB7',x)); via=[(WLX,aisle_y('aB6',88)),(88,aisle_y('aB6',88)),(330,aisle_y('aB6',330)),(350,aisle_y('aB7',350)),ap]
    else:        ap=(x,aisle_y(a,x)); via=[(WLX,aisle_y(a,88)),(88,aisle_y(a,88)),ap]
    if mouth_open(a):
        my=aisle_y(a,500 if a!='aB1' else 385); mx=(drive_x(my)-14) if a!='aB1' else 388.0
        return 'mouth',[(mx,my),ap]
    return 'wl',via
def stall_access_wl(s):
    x,y=s['p']; a=s['aisle']
    if a=='wl': return 'wl',[(WLX,y),(WLX+2,y)]
    if a=='vA':  return 'wl',[(WLX,aisle_y('aA1',88)),(88,aisle_y('aA1',88)),(322,aisle_y('aA1',322)),(322,y)]
    if a=='aB7': return 'wl',[(WLX,aisle_y('aB6',88)),(88,aisle_y('aB6',88)),(330,aisle_y('aB6',330)),(350,aisle_y('aB7',350)),(x,aisle_y('aB7',x))]
    return 'wl',[(WLX,aisle_y(a,88)),(88,aisle_y(a,88)),(x,aisle_y(a,x))]
GB_IN=[(404,385),(402,340),(402,250),(398,170)]
GATEB_IN=[(1529,401.3)]+belvo_e(1529,430)[1:]+GB_IN
def to_gate(g,from_east):
    if g=='A': return (belvo_e(1529,80)+[(51,383)] if from_east else belvo_w)+[GATE_A,(WLX,330)]
    return (GATEB_IN if from_east else belvo_w+belvo_e(60,404)[1:]+GB_IN)
def keep_right(path,d):   # shift a polyline d ft to the right of travel (two-way aisles/lanes); first & last points kept
    p=[np.array(q,float) for q in path]; out=[tuple(p[0])]
    for i in range(1,len(p)-1):
        a=p[i]-p[i-1]; b=p[i+1]-p[i]; na=np.linalg.norm(a); nb=np.linalg.norm(b)
        if na<1e-6 or nb<1e-6: out.append(tuple(p[i])); continue
        ra=np.array([a[1],-a[0]])/na; rb=np.array([b[1],-b[0]])/nb; m=ra+rb; nm_=np.linalg.norm(m)
        out.append(tuple(p[i]+(m/nm_)*d/max(0.5,np.dot(m/nm_,ra))) if nm_>1e-6 else tuple(p[i]))
    out.append(tuple(p[-1])); return [P2(q) for q in out]
def car_route(s,gate,from_east):
    kind,path=stall_access(s)
    pre=to_gate(gate,from_east)
    if gate=='A':       # Gate A: straight down the west lane to the aisle
        _,via=stall_access_wl(s); return pre+via
    if kind=='mouth':   # Gate B: down the drive to the aisle mouth
        my=path[0][1]; return pre+[p for p in DRIVE if p[1]<170 and p[1]>my]+path
    # Gate B -> the gap -> Lane 1 aisle (aB1) west -> west lane -> down/up to the aisle
    yb=aisle_y('aB1',200); return pre+[(392,156),(388,yb),(88,yb),(WLX,yb)]+path
def stall_score(s,t=0): return (math.dist(s['p'],ENTRANCE)+(0 if s['lot']=='B' else 60)+(1000 if s['row']=='B5S' else 0)   # v2: Lane 5 S (beside Row 2 N trucks) is the last row filled
                                +(500 if HCM and s['row']=='B4S' and t<ROW1_OPEN else 0))   # crew tweak: Lane 4 S (beside Row 1 N) filled last while Row 1 is loaded
# demand model -----------------------------------------------------------------
def fan_events():
    ev=[]
    for i,(nm,cls,area,ci,wu,wus,perf,*_) in enumerate(bands):
        n=STUD[cls]; early=cls in('A','AA')
        for _ in range(n):
            a=perf-random.uniform(12,75)
            if early: lv=(perf+random.uniform(12,45)) if random.random()<0.62 else (AWARDS1+20+random.uniform(0,25))
            else:     lv=(perf+random.uniform(12,45)) if random.random()<0.25 else (AWARDS2+20+random.uniform(0,30))
            ev.append((a,lv,early,nm))
    for _ in range(150):   # host band families / general public for the evening
        ev.append((T(19,0)+random.uniform(-60,60),AWARDS2+20+random.uniform(0,30),False,'Miamisburg'))
    return ev
EV=fan_events()
def occupancy(evs,t): return sum(1 for a,l,*_ in evs if a<=t<l)
TARGET_MORNING=190                         # morning peak ~half the lot ('about half capacity most of the morning' - Jarrett)
TARGET_PEAK={'expected':420,'heavy':500}[DEMAND]   # evening peak demand (cars wanting a spot at once); 354 = North capacity
def make_cars(target_peak,rng):
    em=[e for e in EV if e[2]]; ee=[e for e in EV if not e[2]]
    m_occ=max(occupancy(em,t) for t in np.arange(T(12,30),T(16,30),5)); fm_=TARGET_MORNING/m_occ   # morning PEAK held to ~half the lot
    em=rng.sample(em,min(len(em),int(round(len(em)*fm_)))) if fm_<1 else em+rng.choices(em,k=int(round(len(em)*(fm_-1))))
    base_peak=max(occupancy(em+ee,t) for t in np.arange(T(17,0),T(21,0),5))
    ee_occ_peak=max(occupancy(ee,t) for t in np.arange(T(17,0),T(21,0),5))
    fe=(target_peak-(base_peak-ee_occ_peak))/ee_occ_peak
    ee=rng.sample(ee,int(round(len(ee)*fe))) if fe<1 else ee+rng.choices(ee,k=int(round(len(ee)*(fe-1))))
    return sorted(em+ee,key=lambda e:e[0])
GRASS_CAP=150
VIA_PT=set()
def assign(cars,rng):
    for s_ in STALLS: s_['free']=-1e9
    grass=[]; street=[]; parked=[]; full_at=None; VIA_PT.clear()
    for a,lv,early,nm in cars:
        hc=rng.random()<0.06
        avail=[s for s in STALLS if s['free']<=a and s['opens']<=a]
        if hc: pool=[s for s in avail if s['kind']=='hc' and s['opens']>0] or [s for s in avail if s['kind']=='hc'] or [s for s in avail if s['kind']=='hcres'] or [s for s in avail if s['kind']=='reg']
        else:  pool=[s for s in avail if s['kind']=='reg']
        via=False
        if PTC and a>=T_SW and not hc and rng.random()<0.5:   # arriving from the west: Gate A crew sends them through the pull-through to Lanes 2-3
            pp=[s for s in pool if s['pt']]
            if pp: pool=pp; via=True
        if not pool:
            if full_at is None: full_at=a
            if len([g for g in grass if g[1]>a])<GRASS_CAP: grass.append((a,lv))
            else: street.append((a,lv))
            continue
        best=sorted(pool,key=lambda s:stall_score(s,a)+rng.uniform(0,40))[0]; best['free']=lv+0.5
        if via: VIA_PT.add(len(parked))
        parked.append((a,lv,best,hc))
    return parked,grass,street,full_at
SENS={}
for tp in (300,350,380,420,460,500):
    r=random.Random(7); cs=make_cars(tp,r); pk,gr,stt,fa=assign(cs,r)
    SENS[tp]={'cars':len(cs),'overflow':len(gr)+len(stt),'full_at':(round(fa,1) if fa else None)}
_r=random.Random(int(os.environ.get('CARSEED','7'))); CARS=make_cars(TARGET_PEAK,_r)   # CARSEED: re-roll the spectator cars to see run-to-run noise
parked,grass,street,FULL_AT=assign(CARS,_r)
def pt_route_in(s):   # Gate A -> west lane -> pull-through (one way east) -> cut through B2's east end -> Lane 2 aisle west to the stall
    x=s['p'][0]; ya=aisle_y('aB2',377)
    return belvo_w+[GATE_A,(WLX,330),(WLX,PT_Y),(84,PT_Y),(304,PT_Y),(345,PT_Y-4),(377,150),(377,ya),(x,aisle_y('aB2',x))]
def pt_route_out(s):  # east along the Lane 2 aisle to the drive, up to the gap, out Gate B
    my=aisle_y('aB2',500); x=s['p'][0]
    return [(x,aisle_y('aB2',x)),(drive_x(my)-14,my)]+[p for p in drive_up if p[1]>my]+belvo_e(430,1529)
for i_,(a,lv,s,hc) in enumerate(parked):
    from_east=random.random()<0.5
    if SOUTH: gate='A' if (s['lot']=='A' or not from_east) else 'B'
    else:     gate='B'
    if V1X and s['row'] in('B2S_','B3N_'):   # late show: Gate B -> turn off at the gap into the coned lane through the wedge -> Lane 2 aisle
        pre=to_gate('B',from_east); pre=pre[:pre.index((402,250))+1]
        x=s['p'][0]; ya=aisle_y('aB2',357)
        path=keep_right(pre+[P2(q) for q in LATE[1:]]+[(357.0,ya),(x,aisle_y('aB2',x))],4.0); ap=path[-1]
        out=keep_right(pt_route_out(s),4.0); out=[ap]+out[1:]
    elif i_ in VIA_PT:
        path=keep_right(pt_route_in(s),4.0); ap=path[-1]; out=keep_right(pt_route_out(s),4.0); out=[ap]+out[1:]
    else:
        path=keep_right(car_route(s,gate,from_east),4.0); ap=path[-1]
        out=keep_right(car_route(s,gate,from_east)[::-1],4.0); out=[ap]+out[1:]
    t_in=a-plen(path)/CAR
    leg_in=(t_in,path,CAR); leg_park=(a,[ap,s['p']],200); leg_back=(lv,[s['p'],ap],150,'rev')
    add('car',f"{'HC ' if hc else ''}car {len(entities)}",[leg_in,leg_park,leg_back,(lv+0.25,out,CAR)],extra={'vkind':'car','hc':hc,'row':s['row'],**({'via':'pull-through'} if i_ in VIA_PT else {})})
# ---------------- static layers / outputs ----------------
K=dict(O); K.update(N); K['Warm up A']=N['Warm Up A']
def strip(key,side,depth=18,n_keep=None):
    p=N[NM[key]]; a=np.array(p[0],float); b=np.array(p[-1],float); u=(b-a)/np.linalg.norm(b-a); nrm=np.array([-u[1],u[0]])
    sg=(1 if (side=='N')==(nrm[1]>0) else -1) if side in('N','S') else (1 if (side=='E')==(nrm[0]>0) else -1)
    if n_keep: b=a+(b-a)*n_keep
    return [P2(a),P2(b),P2(b+nrm*sg*depth),P2(a+nrm*sg*depth)]
for rid,key,side,n,ais,kind,plans in STALLROWS:
    if not ((('S' if SOUTH else 'N') in plans) or (FLIP and 'F' in plans)) or (kind=='eve2' and not V2): continue
    lab={'reg':'spectators','eve':'spectators after ~5:30','eve2':'spectators after ~5:30','hc':'handicap','hcres':'reserve handicap'}[kind]
    poly=strip(key,side,n_keep=(12/26 if rid=='B9E12' else None))
    if rid=='B9E12': poly=strip(key,side); a,b,c,d=poly; poly=[a,(a[0]+(b[0]-a[0])*12/26,a[1]+(b[1]-a[1])*12/26),(d[0]+(c[0]-d[0])*12/26,d[1]+(c[1]-d[1])*12/26),d]
    nm_=f"{rid.rstrip('_r12E')} ({(n-2) if (PTC and rid=='B2S_') else n if rid!='B9E12' else 12})"
    if kind in('eve','eve2'):
        if HCM and rid=='B5N':
            xs=[q[0] for q in side_stalls('B5','N',47)]; xh=EAST_HC_X-4.5; x1=max(xs)+4.5; y=lambda x:LY('B5',x)
            BAYPOLYS.append({'name':f"{rid} east (22): evening handicap",'style':'spec','pts':[(xh,y(xh)),(x1,y(x1)),(x1,y(x1)+18),(xh,y(xh)+18)],'t0':ROW1_OPEN})
            nm_=f"{rid} (25)"
        if not FLIP: BAYPOLYS.append({'name':f"{nm_}: closed until {fm(ROW1_OPEN)}",'style':'cone','pts':poly,'t1':ROW1_OPEN})   # flipped: the truck bays already show it; an exit-only cone line closes Lot B's east end instead
        BAYPOLYS.append({'name':f"{nm_}: spectators from {fm(ROW1_OPEN)}",'style':'spec','pts':poly,'t0':ROW1_OPEN})
    else:
        BAYPOLYS.append({'name':f"{nm_}: {lab}",'style':'cone' if kind=='hcres' else 'spec','pts':poly})
def ribbon(pl,w):   # thin polygon around a polyline (for drawing a path as a labelled strip)
    p=[np.array(q,float) for q in pl]; L=[];Rr=[]
    for i,q in enumerate(p):
        d=(p[min(i+1,len(p)-1)]-p[max(i-1,0)]); d=d/np.linalg.norm(d); n_=np.array([-d[1],d[0]])*w/2
        L.append(P2(q+n_)); Rr.append(P2(q-n_))
    return L+Rr[::-1]
def cone_line(f,x0,x1,t0=None,t1=None,name='cone line'):   # 2-ft band along y=f(x)
    b={'name':name,'style':'cone','pts':[(x0,f(x0)),(x1,f(x1)),(x1,f(x1)-2),(x0,f(x0)-2)]}
    if t0 is not None: b['t0']=t0
    if t1 is not None: b['t1']=t1
    BAYPOLYS.append(b)
if SOUTH:   # north edge of the truck area; moves to Row 2's north edge when Row 1 clears
    cone_line(lambda x:LY('B5',x)+18,92,505,t1=ROW1_OPEN)
    cone_line(lambda x:strip_edges(2,x)[0],93,520,t0=ROW1_OPEN)
elif FLIP:  # south edge of the Lot B truck block; after the early trucks leave it moves up to Lane 2's line (Lane 2 N stays closed as a buffer)
    cone_line(lambda x:LY('B3',x)+1,86,385,t1=ROW1_OPEN)
    cone_line(lambda x:LY('B2',x)+1,86,(348 if V1X else 386),t0=ROW1_OPEN,name='cone line (Lane 2 N closed)')
    EXIT_ONLY=[(366.0,187.0),(366.0,144.0),(386.0,127.0),(385.0,66.0)]   # Lot B's east end, wedge mouth -> end of Lane 3's line
    BAYPOLYS.append({'name':f"EXIT ONLY: buses & trucks out, no cars in (until {fm(ROW1_OPEN)})",'style':'cone','pts':ribbon(EXIT_ONLY,3),'t1':ROW1_OPEN})
else:
    cone_line(lambda x:LY('B3',x)+1,86,303)
_bn=np.array([-bdu[1],bdu[0]])
if not PT: BAYPOLYS.append({'name':'bus drop (Lot A/B bands)','style':'bus','pts':[P2(BD0+_bn*6),P2(BD1+_bn*6),P2(BD1-_bn*6),P2(BD0-_bn*6)]})
else:
    PTPOLY=[(84,PT_Y-8),(304,PT_Y-8),(304,PT_Y+8),(84,PT_Y+8)]
    ARROWS=[[(x0,PT_Y+4),(x0+14,PT_Y),(x0,PT_Y-4)] for x0 in (110,160,210,260,320)]+[[(345,PT_Y+1),(358,PT_Y-8),(347,PT_Y-7)]]
    if T_SW is None:
        BAYPOLYS.append({'name':'bus pull-through: ONE WAY → buses only, no cars','style':'bus','pts':PTPOLY})
        for a_ in ARROWS: BAYPOLYS.append({'name':'','style':'bus','pts':a_})
    else:
        lab0='bus pull-through: ONE WAY → buses only, no cars' if not PTC else f'bus pull-through: ONE WAY → buses only, no cars until {fm(T_SW)}'
        BAYPOLYS.append({'name':lab0,'style':'bus','pts':PTPOLY,**({'t1':T_SW} if PTC else {})})
        for a_ in ARROWS: BAYPOLYS.append({'name':'','style':'bus','pts':a_,**({'t1':T_SW} if PTC else {})})
        if PTC:
            BAYPOLYS.append({'name':f'ONE WAY → spectator cars from Gate A to Lanes 2-3 (from {fm(T_SW)})','style':'spec','pts':PTPOLY,'t0':T_SW})
            for a_ in ARROWS: BAYPOLYS.append({'name':'','style':'arrow','pts':a_,'t0':T_SW})
            xs=sorted(q[0] for q in side_stalls('B2','S',33)); w=xs[-1]-xs[-2]; x0c,x1c=xs[-2]-w/2,xs[-1]+w/2
            BAYPOLYS.append({'name':'B2 east 4 stalls coned: cut-through','style':'cone','pts':[(x0c,LY('B2',x0c)+18),(x1c,LY('B2',x1c)+18),(x1c,LY('B2',x1c)-18),(x0c,LY('B2',x0c)-18)],'t0':T_SW})
_c0=np.array(CQ[-2]);_c1=np.array(CQ[-1]);_cu=(_c1-_c0)/np.linalg.norm(_c1-_c0);_cn=np.array([-_cu[1],_cu[0]])
BAYPOLYS.append({'name':'bus drop (Lot C)','style':'bus','pts':[P2(_c0+_cn*6),P2(_c1+_cn*6),P2(_c1-_cn*6),P2(_c0-_cn*6)]})
BAYPOLYS.append({'name':'Lakota West: 6 buses + 2 semis','style':'truck','pts':[P2(np.array(p)+np.array([0,7])) for p in LWL]+[P2(np.array(p)-np.array([0,7])) for p in LWL[::-1]]})
SPEC=[k for k in N if k.startswith('Spectator Path')][0]
PATHS=(['Path from warm up A, B, and C to performance - South Lot Plan','Path back to Lot B - South Lot Plan','Main Sidewalk Around School','Do Not Enter, Moveable - South Lot PLan']
       if SOUTH else ['Path from warm up A, B, and C to performance - South Lot Plan','Band Exit Option 1, narrow 65" gate','Prop Staging Path for Next Band','Exit Path back to Lot A - North Lot Plan','Exit Path Back to Lot B - North Lot Plan','Lot A Path to Warm up A','Lot B Path To Warm up A','Main Sidewalk Around School'])+['Main Band Entrance to Staging','Band Exit Option 2, Same as Entrance','Lot C Bus Drop Off Path']+(['Less Steep Entrance for Frontline or Smaller Props'] if NORTH else [])+(['Lot A or B Bus Drop Off'] if not PT else [])
TITLE={'north_flip_b2':'V1 + late-day car entry via pull-through','north_a':'North Lot Plan (Exit Only drop)','north_flip':'North flipped (early trucks in Lot B)','north_flip_b':'V1.4: North flipped + pull-through drop','north_b':'North Lot Plan (Lot B pull-through drop)','south':'South Lot Plan','south_v2':'South v2 (Row 2 narrowed, all of Lane 5 back)','south_hc':'South + crew tweaks','south_v2hc':'South v2 + crew tweaks'}[PLAN]
caps={'regular':sum(1 for s in STALLS if s['kind']=='reg' and s['opens']<0),'evening_extra':sum(1 for s in STALLS if s['opens']>0 and s['kind']=='reg'),'hc_evening':sum(1 for s in STALLS if s['opens']>0 and s['kind']=='hc'),'hc':sum(1 for s in STALLS if s['kind']=='hc'),'hc_reserve':sum(1 for s in STALLS if s['kind']=='hcres')}
for b in BAYPOLYS:
    if b.get('style')!='truck': continue
    nm=b['name'].replace(' (evening)','')
    if nm[:1]=='C' and nm[1:2].isdigit(): nm=nm.split(' ',1)[1]
    if nm.startswith('Lakota'): nm='Lakota West'
    outs=[e['legs'][-1]['t0'] for e in entities if e['kind']=='truck' and e.get('band')==nm]
    if outs: b['t1']=round(max(outs)+0.5,2)
    if '(evening)' in b['name'] and nm in info: b['t0']=round(info[nm].get('lane_free',0),2)
def _bay(b):
    o={'name':b['name'],'style':b.get('style',''),'pts':[P2(p) for p in b['pts']]}
    for k in('t0','t1'):
        if b.get(k) is not None: o[k]=b[k]
    return o
POSTS=[]
if V1X:
    T_GA=round(max(g['t1'] for e in entities if e['kind'] in('truck','bus') for g in e['legs'][:1] if any(abs(q[0]-GATE_A[0])<3 and abs(q[1]-GATE_A[1])<3 for q in g['pts']))+1.0,2)
    BUSTRK=[tuple(p) for p in N['Bus and Truck ONLY entrance path - no specators']]
    BAYPOLYS.append({'name':'Gate A: trucks & buses ONLY, no spectators','style':'bus','pts':ribbon(BUSTRK,10),'t1':T_GA})
    BAYPOLYS.append({'name':f'Gate A BLOCKED from {fm(T_GA)} (all trucks/buses in)','style':'cone','pts':ribbon([(48,360),(92,357)],8),'t0':T_GA})
    BAYPOLYS.append({'name':'All-day spectator entrance','style':'spec','pts':ribbon(N['All Day Entrance to Parking'][1:],8)})
    BAYPOLYS.append({'name':f'Late-show entrance (from {fm(ROW1_OPEN)})','style':'spec','pts':ribbon(LATE[1:],8),'t0':ROW1_OPEN})
    BAYPOLYS.append({'name':'coned path','style':'cone','pts':ribbon(N['Coned Path for Late Entry to Spectator Parking'],3),'t0':ROW1_OPEN})
    xs=[q[0] for q in side_stalls('B2','S',33) if LATE_X0<=q[0]<=LATE_X1]; x0c,x1c=min(xs)-4.5,max(xs)+4.5
    BAYPOLYS.append({'name':'B2 2+2 stalls coned (late-show lane)','style':'cone','pts':[(x0c,LY('B2',x0c)+18),(x1c,LY('B2',x1c)+18),(x1c,LY('B2',x1c)-18),(x0c,LY('B2',x0c)-18)],'t0':ROW1_OPEN})
    BAYPOLYS.append({'name':'Judge parking (first in, last out)','style':'truck','pts':ribbon(N['Judge Parking ( Will get there before the show, and last to leave )'],10)})
    BAYPOLYS.append({'name':'Water station','style':'spec','pts':ribbon(N['Water Station'],6)})
    m=N['Gate B - Student Traffic Monitor Position with Golf Cart']; POSTS.append([round((m[0][0]+m[-1][0])/2,1),round((m[0][1]+m[-1][1])/2,1),'Student traffic monitor (golf cart)'])
static={'kml':K,'bays':[_bay(b) for b in BAYPOLYS],'awards':[AWARDS1,AWARDS2],'posts':POSTS,'paths':PATHS,
        'scenario':TITLE,'plan':PLAN,'demand':DEMAND,'buslot_cap':len(BAYS),'buslot_south_row':len(BAYS_S),'overflow_buses':len(OVF_USED),'north_row_buses':len(NROW_USED),'north_row_times':[fm(x) for x in sorted(NROW_USED)],
        'spec_caps':caps,'spec_cap_total':caps['regular']+caps['evening_extra'],'row1_opens':ROW1_OPEN,'notes':NOTES,
        'cars':{'total':len(CARS),'parked':len(parked),'grass':len(grass),'street':len(street),'target_peak':TARGET_PEAK,'target_morning':TARGET_MORNING,'full_at':FULL_AT},'sensitivity':SENS}
# ---- hold check: an early truck leaving while a late band's bus is moving, or a band is walking, within reach -> the staffer holds that truck 30 s; re-run
def _pos(e,t):
    L=e['legs']
    if t<L[0]['t0'] or t>L[-1]['t1']: return None
    cur=[g for g in L if g['t0']<=t][-1]; p=cur['pts']
    if t>=cur['t1']: return (p[-1][0],p[-1][1],False)
    segs=[math.dist(p[i],p[i+1]) for i in range(len(p)-1)]; want=sum(segs)*(t-cur['t0'])/(cur['t1']-cur['t0']); acc=0
    for i,sg in enumerate(segs):
        if acc+sg>=want or i==len(segs)-1:
            fr=(want-acc)/sg if sg else 0; return (p[i][0]+(p[i+1][0]-p[i][0])*fr,p[i][1]+(p[i+1][1]-p[i][1])*fr,True)
        acc+=sg
def hold_check():
    early=[e for e in entities if e['kind']=='truck' and e['band'] in early_B]
    others=[e for e in entities if (e['kind'] in('bus','truck') and e['band'] not in early_B) or (e['kind']=='band' and e['name'] not in early_B and e['name'] in BD)]
    worst=None
    for e in early:
        g=e['legs'][-1]
        for t in np.arange(g['t0'],g['t1'],1/30):
            p=_pos(e,t)
            if p is None or p[1]<-150 and p[0]>600: continue
            if p[1]>372: continue   # Oct 20: out on Belvo Rd (public road): the exiting truck turns right, eastbound; westbound arrivals are in the other lane
            for o in others:
                q=_pos(o,t)
                if not q or not q[2]: continue
                lim=(46 if o['kind'] in('bus','truck') else 22+math.sqrt(o.get('students',100))*0.9)
                if math.dist(p[:2],q[:2])<lim:
                    k=early_B.index(e['band'])
                    if worst is None or k<worst[0]: worst=(k,e['band'],o['name'],t)
                    break
            else: continue
            break
    return worst
HOLDS=json.loads(os.environ.get('HOLDS','[]'))
w=hold_check()
if w and len(HOLDS)<60:
    k,nm,who,t=w; DEP_OVR[nm]=DEP[nm]+0.5; HOLDS.append([nm,who,round(t,1)])
    env=dict(os.environ,DEP_OVR=json.dumps(DEP_OVR),HOLDS=json.dumps(HOLDS)); import sys; os.execve(sys.executable,[sys.executable]+sys.argv,env)
static['holds']=HOLDS; static['early_dep']={nm:round(DEP[nm],2) for nm in DEP}
OUT=f'out/plan_{PLAN}_{DEMAND}.json' if 'CARSEED' not in os.environ else f"out/_scratch/plan_{PLAN}_seed{os.environ['CARSEED']}.json"
if os.environ.get('ARRTAG'): OUT=f"out/_scratch/arr_{os.environ['ARRTAG']}.json"   # arrival-timing experiments
if not LOTC_ANG: OUT=f"out/_scratch/plan_{PLAN}_lotc_straight.json"   # old straight Lot C lanes, for comparison only
if LOTA_SPLIT!='4': OUT=f"out/_scratch/plan_{PLAN}_lota{LOTA_SPLIT}.json"   # the other Lot A light-pole options, for comparison only
json.dump({'entities':entities,'static':static,'bands':[dict(zip(['name','cls','area','checkin','wu','wustart','perform','semis','boxes','trailers','buses'],b)) for b in bands]+[{'name':HOST,'cls':'AAAAA','area':'H','checkin':H_CI,'wu':'A','wustart':H_WUS,'perform':H_PERF,'semis':0,'boxes':0,'trailers':0,'buses':0,'host':True}],
           'trucks':{nm:{'in':info[nm]['arr'],'out':info[nm]['dep'],'area':info[nm]['area']} for nm in info},
           'lotlabel':{nm:I.get('label','') for nm,I in info.items()},
           'carlog':[(round(a,2),round(l,2),s['row'],int(h)) for a,l,s,h in parked],'grasslog':[[round(x,2) for x in g] for g in grass],'streetlog':[[round(x,2) for x in g] for g in street]},open(OUT,'w'),separators=(',',':'))
print(f"{TITLE} [{DEMAND}] -> {OUT}: {len(entities)} entities, cars {len(CARS)} (parked {len(parked)}, grass {len(grass)}, street {len(street)}), "
      f"spectator stalls {caps}, bus lot {len(BAYS)} bays (south row {len(BAYS_S)}), north-row buses {len(NROW_USED)}, bus overflow {len(OVF_USED)}; "+'; '.join(NOTES))
