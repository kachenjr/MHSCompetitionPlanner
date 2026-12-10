import json, math, numpy as np
F=json.load(open('data/kml.json'))
def T(h,m): return (h-10)*60+m
# ---------------- schedule (check-in, warmup area, warmup start, perform) ----------------
bands=[
 # name, cls, lot, bay, checkin, wu, wustart, perform, semis, boxes, trailers, buses
 ('National Trail','A','A','A2',T(10,55),'A',T(12,10),T(12,55),0,0,1,1),
 ('Grant County','A','A','A4',T(11,10),'B',T(12,25),T(13,10),0,1,1,2),
 ('Madison','A','C','C3',T(11,25),'C',T(12,40),T(13,25),0,1,0,2),
 ('Alter','A','A','A3',T(11,40),'A',T(12,55),T(13,40),0,1,0,1),
 ('Grove City Christian','AA','A','A6',T(12,10),'B',T(13,25),T(14,10),0,1,0,2),
 ('Colerain','AA','C','C2',T(12,25),'C',T(13,40),T(14,25),1,0,0,3),
 ('Franklin','AA','A','A1',T(12,40),'A',T(13,55),T(14,40),1,0,0,3),
 ('Butler','AA','A','A5',T(12,55),'B',T(14,10),T(14,55),0,1,1,2),
 ('West Carrollton','AA','L','WL',T(13,10),'C',T(14,25),T(15,10),0,1,0,2),
 ('Taylor','AA','A','A8',T(13,25),'A',T(14,40),T(15,25),0,1,1,2),
 ('Mason County','AA','A','A7',T(13,40),'B',T(14,55),T(15,40),0,1,0,2),
 ('Brookville','AAA','C','C4',T(15,40),'C',T(16,55),T(17,40),0,1,1,2),
 ('John Hardin','AAA','B','B4',T(15,55),'A',T(17,10),T(17,55),1,0,0,3),
 ('Waynesville','AAA','B','B3',T(16,10),'B',T(17,25),T(18,10),0,1,1,2),
 ('Carroll','AAA','C','C5',T(16,25),'C',T(17,40),T(18,25),0,1,0,2),
 ('Piqua','AAAA','B','B2',T(16,55),'A',T(18,10),T(18,55),1,0,0,4),
 ('Fairborn','AAAA','B','B1',T(17,10),'B',T(18,25),T(19,10),1,0,0,4),
 ('Kings','AAAA','L','KL',T(17,25),'C',T(18,40),T(19,25),1,0,0,4),
 ('Lebanon','AAAA','A','LA1',T(17,40),'A',T(18,55),T(19,40),1,0,0,4),
 ('Olentangy','AAAA','A','LA2',T(17,55),'B',T(19,10),T(19,55),1,1,0,4),
 ('Lakota West','AAAAA','L','LW',T(18,10),'C',T(19,25),T(20,10),2,0,0,6),
]
AWARDS1=T(16,30); AWARDS2=T(20,45)
LAST3=('Lebanon','Olentangy','Lakota West')   # still have instruments at awards -> trucks first
def ready_time(i,cls,nm):
    base=(AWARDS1+22+i*1.5) if cls in('A','AA') else (AWARDS2+22+(i-11)*1.5)   # ~20-minute awards ceremony, then bands release 90 s apart
    return base+(15 if nm in LAST3 else 0)
SEAT=(805,-540)   # visitor-side (east) stands
# ---------------- geometry helpers ----------------
def liney(name,x):
    (x1,y1),(x2,y2)=F[name][0],F[name][1]; return y1+(y2-y1)*(x-x1)/(x2-x1)
LN=F['No Traffic Lane']; north=sorted(LN[0:8]); south=sorted(LN[8:17])
def interp(pl,x):
    for (x1,y1),(x2,y2) in zip(pl,pl[1:]):
        if x1<=x<=x2: return y1+(y2-y1)*(x-x1)/(x2-x1)
    return pl[0][1] if x<pl[0][0] else pl[-1][1]
laneN=lambda x:interp(north,x); laneS=lambda x:interp(south,x); laneC=lambda x:(laneN(x)+laneS(x))/2
laneSpt=lambda x:(x,laneS(x)+9); laneNpt=lambda x:(x,laneN(x)-7); laneCpt=lambda x:(x,laneC(x))
# Lot C axis
O=np.array([1340.0,-188.0]); u=np.array([-0.261,0.964]); u/=np.linalg.norm(u); mN=np.array([u[1],-u[0]])
if np.dot(mN,np.array([92,111]))<0: mN=-mN
cpt=lambda t,w: tuple((O+u*t+mN*w).tolist())
# bay positions (where the primary truck parks: center of semi/box) and lot rows
L3=lambda x: liney('Truck Lot B Line 3',x)
lotA_rows={'A1':(119,223.5),'A2':(223,223.5),'A3':(119,267),'A4':(223,267),'A5':(119,285),'A6':(223,285),'A7':(119,327),'A8':(223,327)}
BIG={'B1':('Truck Lot B Line 1',91),'B2':('Truck Lot B Line 1',234),'B3':('Truck Lot B Line 2',91),'B4':('Truck Lot B Line 2',234)}
MED={'B5':95,'B6':235}
LOTC={'C1':(15,0),'C4':(15,1),'C2':(45,0),'C5':(45,1),'C3':(75,0),'C6':(75,1)}   # lane offset, position (0 south/front, 1 north/back)
# roads (ft)
GATE_A=(71,364); GATE_B=(411,340); GATE_C=(1171,368); GATE_D=(1512,-240); GATE_E=(1422,-1268)
belvo_w=[(-200,394),(-73,394),(51,383)]
belvo_e=lambda x0,x1:[(x,386+0.01*x) for x in np.linspace(x0,x1,6)]
gebhart=[(1566,404),(1564,364),(1559,297),(1547,168),(1521,-181),(1500,-462),(1484,-685),(1470,-870),(1448,-1180),(1438,-1321)]
def geb(y0,y1):
    pts=[p for p in gebhart if min(y0,y1)-1<=p[1]<=max(y0,y1)+1]
    xa=np.interp(y0,[p[1] for p in gebhart[::-1]],[p[0] for p in gebhart[::-1]]); xb=np.interp(y1,[p[1] for p in gebhart[::-1]],[p[0] for p in gebhart[::-1]])
    seq=[(xa,y0)]+ (pts if y1<y0 else pts[::-1]) +[(xb,y1)]
    return seq
diag=[(400,250),(398,160),(406,148),(516,-31),(558,-104),(573,-188),(597,-227)]  # Gate B drive, north->south
def diag_pt(y):  # x on diagonal at y
    for (x1,y1),(x2,y2) in zip(diag,diag[1:]):
        if min(y1,y2)<=y<=max(y1,y2) and y1!=y2: return (x1+(x2-x1)*(y-y1)/(y2-y1),y)
    return (400,y)
exit_only=[(491,57),(520,100),(765,266),(781,302),(792,350),(795,386)]
lane_west=[laneCpt(x) for x in (1420,1360,1261,1150,1062,992,913,834,720,640)]+[(606,-232),(597,-227)]
busLotIn=[GATE_E,(1343,-1250),(1314,-1219),(1287,-1216),(1221,-1233)]
busLotOut=[(1160,-1250),(1221,-1233),(1287,-1216),(1314,-1219),(1343,-1250),GATE_E]
lotC_in=[GATE_C,(1161,282),(1211,278),(1284,247),(1328,211),(1338,170)]
WALK=220; ROAD=1000; LOT=500
def plen(p): return sum(math.dist(p[i],p[i+1]) for i in range(len(p)-1))
entities=[]
def add(kind,name,legs,color=None,size=None,extra=None):
    e={'kind':kind,'name':name,'legs':[]}
    for lg in legs:
        t0,pts,spd=lg[0],lg[1],lg[2]; rev=len(lg)>3
        pts=[(float(x),float(y)) for x,y in pts]
        L=plen(pts); dur=max(0.2,L/spd); d={'t0':float(t0),'t1':float(t0+dur),'pts':pts}
        if rev: d['rev']=1
        e['legs'].append(d)
    if color: e['color']=color
    if size: e['size']=size
    if extra: e.update(extra)
    entities.append(e); return e
def chain(start,*segs):  # consecutive legs with optional dwell: segs = (pts,spd,dwell_after[,'rev'])
    t=start; legs=[]
    for seg in segs:
        pts,spd,dwell=seg[0],seg[1],seg[2]
        legs.append((t,pts,spd,'rev') if len(seg)>3 else (t,pts,spd)); t+=max(0.2,plen(pts)/spd)+dwell
    return legs,t
# ---------------- vehicle timelines ----------------
bayslots={}   # bus parking slots
stripX=[118+(6-i)*44 for i in range(7)]; strip_used=0; late_strip_i=0; exit_used=0; lotC_bus_i=0
NSLOT=10
# Exit Only row (one-way NE to Belvo): bus storage/pickup along the south side; 9 slots
E0=np.array([487.0,81.0]); Ed=np.array([0.852,0.524]); En=np.array([-0.524,0.852]); EANG=math.degrees(math.atan2(0.524,0.852))
EPL=[(487.0,81.0),(765.0,266.0),(781.0,302.0),(792.0,350.0)]
def Epos(sd,off):   # point at distance sd along the Exit Only polyline, offset off to the right (south/east side = -left normal)
    acc=0
    for (x1,y1),(x2,y2) in zip(EPL,EPL[1:]):
        L=math.hypot(x2-x1,y2-y1)
        if acc+L>=sd or (x2,y2)==EPL[-1]:
            f=(sd-acc)/L; dx,dy=(x2-x1)/L,(y2-y1)/L; return (x1+dx*(sd-acc)-(-dy)*off, y1+dy*(sd-acc)-dx*off), math.degrees(math.atan2(dy,dx))
        acc+=L
ES=lambda k: 24+k*40
Eslot=lambda k: Epos(ES(k),6)[0]
Eang=lambda k: Epos(ES(k),6)[1]
Eapp=lambda k: Epos(ES(k)-34,-5)[0]   # approach in the drive lane
Epre=lambda k: Epos(ES(k)-14,6)[0]    # last 14 ft straight along the curb so the bus parks flat
Ein=[(395,152),(406,148),(445,115),(487,81)]
Eout=lambda k:[Eslot(k),Epos(ES(k)+26,-5)[0],Epos(360,-5)[0],(781,302),(792,350),(795,386)]
Efree=[0.0]*9
def pick_E(ready_arrive):
    free=[i for i in range(9) if Efree[i]<=ready_arrive]; k=max(free) if free else min(range(9),key=lambda i:Efree[i]); return k,max(Efree[k],ready_arrive)
aisle_free=0.0
pickupX=[1350-i*44 for i in range(NSLOT)]
slot_free=[0.0]*NSLOT
def pick_slot(ready_arrive):
    # prefer the farthest-west free post so convoys fill from the far end and nobody stops short
    free=[i for i in range(NSLOT) if slot_free[i]<=ready_arrive]
    k=max(free) if free else min(range(NSLOT),key=lambda i:slot_free[i])
    return k,max(slot_free[k],ready_arrive)
BOT=[(531,-1321),(774,-1342),(1144,-1333),(1158,-1266)]
def edge_y(x,pts=BOT):
    pts=sorted(pts)
    for (x1,y1),(x2,y2) in zip(pts,pts[1:]):
        if x1<=x<=x2: return y1+(y2-y1)*(x-x1)/(x2-x1)
    return pts[0][1] if x<pts[0][0] else pts[-1][1]
BAYS=[]   # single row, reverse-angle, fill from the east end
for x in np.arange(1150-14.5,600-0.1,-14.5):
    BAYS.append({'c':(x-13,edge_y(x)+22),'aisle':(x+22,edge_y(x)+70)})
for bb_ in BAYS: bb_['free']=-1e9
def buslot_in(t,pre,leave=1e9):
    trav=plen(pre+[(1160,-1262),(1120,-1272)])/ROAD
    arr=t+trav
    cand=[k for k,bb_ in enumerate(BAYS) if bb_['free']<=arr]
    k=cand[0] if cand else min(range(len(BAYS)),key=lambda i:BAYS[i]['free'])
    bay=BAYS[k]; bay['free']=leave+1.0
    legs=[(t,pre+[(1160,-1262),(1120,-1272),bay['aisle']],ROAD)]
    t2=t+max(0.2,plen(legs[0][1])/ROAD)+0.3
    legs.append((t2,[bay['aisle'],bay['c']],250,'rev'))
    return legs,bay
def buslot_out(bb): return [bb['c'],bb['aisle'],(bb['aisle'][0]+40,bb['aisle'][1]+2)]+busLotOut
lane_slot_i=0
depart1=[]  # (band, time) for afternoon
for i,(nm,cls,lot,bay,ci,wu,wus,perf,ns,nb,nt,nbus) in enumerate(bands):
    arrive=ci-15; busdrop=None; busdrop_board=None
    # ---- truck route in ----
    if lot=='A':
        if bay=='LA1': rows=[(223,327)]
        elif bay=='LA2': rows=[(223,223.5)]
        else: rows=[lotA_rows[bay]]
        for j in range(ns+nb+nt):
            rx,ry=rows[j%len(rows)]; kind=['semi']*ns+['box']*nb+['trailer']*nt; kind=kind[j]
            park=(rx+36 if kind=='semi' else rx+13+ (29 if j>0 and len(rows)==1 else 0), ry+(0 if j==0 else 5))
            if bay=='LA2' and kind=='box': park=(rx-50,ry)   # Olentangy's box truck behind its semi
            legs_in,_=chain(arrive-5,(belvo_w+[GATE_A,(70,ry)],ROAD,0),([(70,ry),(87,ry),park],LOT,0))
            depart=ready_time(i,cls,nm)+12
            out=[park,(335,ry),(335,215),(328,197),(330,168),(385,160),(409,150),(400,250),GATE_B,(420,385)]+belvo_e(430,1529)
            legs_out,_=chain(depart,(out,LOT,0))
            add('truck',f'{nm} {kind}',legs_in+legs_out,extra={'vkind':kind,'band':nm})
    elif lot=='B':
        GAP=(395.0,152.0)
        # Lot B, module layout (the earlier version) with 105-ft bays so x 300-395 stays open as the egress wedge to the gap:
        #  y 162-180 edge row: AAA rigs (B6 Brookville east, B5 Waynesville west) | 142-162 bus pull-through | 124-142 Line 1 north row: semis (B2 Piqua east, B1 Fairborn west)
        #  106-124 Line 1 south row (box trucks) | 80-106 staging aisle | 62-80 Line 2 north row: semis (B4 Lebanon east, B3 Olentangy west) | 44-62 Line 2 south row: Olentangy box
        #  3-44: afternoon bus strip (two rows), Lebanon/Olentangy buses take it over after 5 PM.  Everyone exits east into the wedge and out the gap.
        BAYX={'B1':80,'B2':185,'B3':80,'B4':185,'B5':80,'B6':185}
        xa=BAYX[bay]; ang=0
        if bay in ('B1','B2'):   vehicles=[('semi',(xa+105-36,133))]
        else:                    vehicles=([('semi',(xa+105-36,115))] if ns else [('box',(xa+105-13,115)),('trailer',(xa+105-46,115))])   # Line 1 south row
        for kind,park in vehicles:
            yw=park[1]
            legs_in,_=chain(arrive-5,(belvo_w+[GATE_A,(70,yw)],ROAD,0),([(70,yw),(92,yw),park],LOT,0))
            depart=ready_time(i,cls,nm)+12
            out=[park,(300,yw),(335,yw+12),(365,125),(380,142),(395,152),(406,170),(402,250),GATE_B,(420,385)]+belvo_e(430,1529)
            legs_out,_=chain(depart,(out,LOT,0))
            add('truck',f'{nm} {kind}',legs_in+legs_out,extra={'vkind':kind,'band':nm,'ang':ang})
    elif lot=='C':
        # last year's pattern: angled 2-line bays (27 ft) on the bus striping with a 1-line egress strip between bays; trucks nose-in toward the SW curb,
        # back into the egress strip / aisle to turn, then forward out the south exit. Lane C1 = the entrance road (pull-through, box trucks only).
        bL=np.array(F['Lot C School Bus 2 ex'][0]); dC=np.array([math.cos(math.radians(58)),math.sin(math.radians(58))]); nC=np.array([-dC[1],dC[0]]); stepC=nC*13.5+dC*12.2
        CB={'C2':-6.5,'C3':-3.5,'C4':-0.5,'C5':2.5}   # bay centre line index (two lines each), egress strips at -4.5,-1.5,1.5,4.5
        if bay=='C1':
            park=(1300,215); kind='box'   # along the entrance road, east side, pull-through
            legs_in,_=chain(arrive-5,(belvo_e(-200,1150)+[GATE_C],ROAD,0),(lotC_in[:4]+[park],LOT,0))
            out=[park,(1335,170),cpt(0.703*105+230,105),cpt(60,105),cpt(0.703*60-15,60),(1370,-175),(1430,-225),GATE_D]+geb(-240,404)
            legs_out,_=chain(ready_time(i,cls,nm)+12,(out,LOT,0))
            add('truck',f'{nm} {kind}',legs_in+legs_out,extra={'vkind':kind,'band':nm,'ang':75})
        else:
            kidx=CB[bay]; sline=bL+stepC*(kidx-0.5); bline=bL+stepC*(kidx+0.5)
            kind='semi' if ns else 'box'
            park=tuple(sline+dC*(28+36 if ns else 28+13)); angC=58+180   # nose 28 ft off the SW curb (the painted bus-line start); bus lane in front
            if nt and not ns:
                tp=tuple(bline+dC*(30)); add('truck',f'{nm} trailer',[(arrive-4.6,belvo_e(-200,1150)+[GATE_C],ROAD),(arrive-4.6+plen(belvo_e(-200,1150)+[GATE_C])/ROAD+0.1,lotC_in+[cpt(0.703*105+230,105),tuple(bline+dC*100),tp],LOT),(ready_time(i,cls,nm)+13,[tp,tuple(bline+dC*95)],150,'rev'),(ready_time(i,cls,nm)+13.3,[tuple(bline+dC*95),cpt(0.703*105-20,105),(1375,-178),(1430,-225),GATE_D]+geb(-240,404),LOT)],extra={'vkind':'trailer','band':nm})
            aislept=tuple(sline+dC*(118 if kidx<4 else 106))
            legs_in,_=chain(arrive-5,(belvo_e(-200,1150)+[GATE_C],ROAD,0),(lotC_in+[cpt(0.703*105+230,105),aislept],LOT,0),([aislept,park],200,0))
            if nb and ns: pass
            if nb and not ns: pass
            depart=ready_time(i,cls,nm)+12
            # turn: back out NE into the egress strip/aisle, then forward south along the aisle to the exit
            backpt=tuple(sline+dC*(114 if kidx<4 else 104))
            legs_out,_=chain(depart,([park,backpt],150,0,'rev'),([backpt,cpt(0.703*105-20,105),(1375,-178),(1430,-225),GATE_D]+geb(-240,404),LOT,0))
            add('truck',f'{nm} {kind}',legs_in+legs_out,extra={'vkind':kind,'band':nm})
            if nb and ns:
                bp=tuple(bline+dC*(28+13)); add('truck',f'{nm} box',[(arrive-4.5,belvo_e(-200,1150)+[GATE_C],ROAD),(arrive-4.5+plen(belvo_e(-200,1150)+[GATE_C])/ROAD+0.1,lotC_in+[cpt(0.703*105+230,105),tuple(bline+dC*118),bp],LOT)]+[(depart+1,[bp,tuple(bline+dC*114)],150,'rev'),(depart+1.3,[tuple(bline+dC*114),cpt(0.703*105-20,105),(1375,-178),(1430,-225),GATE_D]+geb(-240,404),LOT)],extra={'vkind':'box','band':nm})
    elif lot=='L':
        if nm=='Lakota West': arrive=T(15,0); spots=[(laneSpt(1290),'S'),(laneSpt(1190),'S')]
        elif nm=='Kings':     spots=[(laneNpt(1300),'N')]
        else:                 spots=[(laneSpt(1448),'S')]     # West Carrollton box truck, east of the Lot C exit mouth, clear of Gate D
        for j,(park,side) in enumerate(spots):
            kind='semi' if ns else 'box'
            cx=park[0]
            legs_in,_=chain(arrive-5+j*0.5,(geb(404,-240)+[GATE_D,(1480,laneC(1480)),(min(1400,cx+60),laneC(min(1400,cx+60))),(cx+40,park[1]),park],ROAD,0))
            out=[park]+[laneSpt(x) for x in (cx-60,900,834,720,640)]+[(606,-232),(597,-227),(573,-188),(516,-31),(437,141),(406,170),(402,250),GATE_B,(420,385)]+belvo_e(430,1529)
            legs_out,_=chain(ready_time(i,cls,nm)+12+j*1.5,(out,LOT,0))
            add('truck',f'{nm} {kind}{" "+str(j+1) if len(spots)>1 else ""}',legs_in+legs_out,extra={'vkind':kind,'band':nm})
    # ---- buses ----
    for b in range(nbus):
        tb=arrive+b*0.6
        if lot in ('A','B'):
            if bay=='LW':   # buses park in Lot A center rows
                park=(110+(b%3)*46, 267 if b<3 else 285)
                legs,tend=chain(tb,(belvo_w+[GATE_A,(70,park[1])],ROAD,0),([(70,park[1]),(87,park[1]),park],LOT,0))
                out=[park,(335,park[1]),(335,215),(328,197),(330,168),(385,160),(409,150),(400,250),GATE_B,(420,385)]+belvo_e(430,1529)
                lo,_=chain(ready_time(i,cls,nm)+4+b*0.4,(out,LOT,0)); add('bus',f'{nm} bus {b+1}',legs+lo,extra={'band':nm}); continue
            if cls in ('A','AA'):   # drop in Lot A's painted aisle next to the trucks, pull through, then park in the Lot B strip (the wall) and board there after awards
                ry=rows[0][1]; AY=245.5 if ry<276 else 306.5
                dropx=min(300,rows[0][0]+20)-b*44
                legs,tend=chain(tb,(belvo_w+[GATE_A,(70,AY)],ROAD,0),([(70,AY),(87,AY),(dropx,AY)],LOT,3))
                busdrop=(dropx,AY)
                EARLY=('National Trail','Grant County','Alter','Grove City Christian','Franklin')   # 9 buses: stored on the Exit Only row
                if nm in EARLY:
                    k=8-exit_used; exit_used+=1; sx,sy=Eslot(k)   # first bus to the far (Belvo) end
                    l2,_=chain(tend,([(dropx,AY),(335,AY),(335,215),(328,197),(330,168),(385,160)]+Ein+[Eapp(k),Epre(k),(sx,sy)],LOT,0))
                    busdrop_board=(sx,sy); dep=ready_time(i,cls,nm)+3+b*0.4
                    l3,_=chain(dep,(Eout(k)+belvo_e(800,1529),LOT,0)); add('bus',f'{nm} bus {b+1}',legs+l2+l3,extra={'band':nm}); continue
                else:   # later afternoon Lot A bands: bus lot, the band walks there after awards
                    pre=[(dropx,AY),(335,AY),(335,215),(328,197),(330,168),(385,160),(406,170),(402,250),GATE_B,(420,385)]+belvo_e(430,1529)+geb(404,-1268)+busLotIn
                    l2,bb=buslot_in(tend,pre,leave=ready_time(i,cls,nm)+18); busdrop_board=bb['c']; dep=ready_time(i,cls,nm)+14+b*0.4
                    l3,_=chain(dep,(buslot_out(bb)+geb(-1268,-240)+geb(-240,404),ROAD,0)); add('bus',f'{nm} bus {b+1}',legs+l2+l3,extra={'band':nm}); continue
                busdrop_board=(sx,sy)
                dep=ready_time(i,cls,nm)+3+b*0.4
                out=([(sx,sy),(92,sy),(70,sy),(70,200),GATE_A]+belvo_w[::-1][1:]+[(-400,394)]) if nbus>1 else [(sx,sy),(335,sy),(335,215),(328,197),(330,168),(385,160),(406,170),(402,250),GATE_B,(420,385)]+belvo_e(430,1529)
                l3,_=chain(dep,(out,LOT,0))
                add('bus',f'{nm} bus {b+1}',legs+l2+l3,extra={'band':nm})
            elif nm in ('Lebanon','Olentangy'):   # straight to the Exit Only row via Gate B; kids walk through the gap to their bays
                k,arr=pick_E(tb+5)
                legs,tend=chain(tb,(belvo_w+belvo_e(60,420)+[GATE_B,(402,250),(406,170)]+Ein+[Eapp(k),Epre(k),Eslot(k)],ROAD,0))
                busdrop=Eslot(k); busdrop_board=Eslot(k); dep=ready_time(i,cls,nm)+3+b*0.4; Efree[k]=dep+1
                l3,_=chain(dep,(Eout(k)+belvo_e(800,1529),LOT,0)); add('bus',f'{nm} bus {b+1}',legs+l3,extra={'band':nm})
            else:   # AAA/AAAA: drop in the aisle between the B5/B6 strip and the big bays, then to the bus lot
                DY=liney('Truck Lot B Line 1',200)+30
                # convoy drops along the bus pull-through (y=167) between the Lot A fence and lane 1; lead bus to the east end
                PT=171.0; dropx=290-b*44; dropq=[(70,PT),(92,PT),(dropx,PT)]   # pull-through = the old edge stall row along the Lot A fence
                legs,tend=chain(tb,(belvo_w+[GATE_A,(70,PT)],ROAD,0),(dropq,LOT,3))
                DY=PT
                dropx_pt=dropq[-1]
                busdrop=dropx_pt
                l2,bb=buslot_in(tend,[dropx_pt,(380,DY),(395,160),(406,170),(402,250),GATE_B,(420,385)]+belvo_e(430,1529)+geb(404,-1268)+busLotIn,leave=ready_time(i,cls,nm)+18)
                band_ready=ready_time(i,cls,nm)
                busdrop_board=bb['c']; dep=band_ready+14+b*0.4   # band walks to the bus lot (~12 min), boards, buses leave via Gate E
                l3,_=chain(dep,(buslot_out(bb)+geb(-1268,-240)+geb(-240,404),ROAD,0)); l4=[]
                add('bus',f'{nm} bus {b+1}',legs+l2+l3+l4,extra={'band':nm})
        elif lot=='C':
            bL=np.array(F['Lot C School Bus 2 ex'][0]); dC=np.array([math.cos(math.radians(58)),math.sin(math.radians(58))]); nC=np.array([-dC[1],dC[0]]); stepC=nC*13.5+dC*12.2
            CBi={'C2':-6.5,'C3':-3.5,'C4':-0.5,'C5':2.5}[bay]
            apt=bL+stepC*CBi+dC*(-14)   # SW bus lane, in front of the bay's truck nose
            # express as axis coordinate t along the lot for the queue
            tN=0.703*105+235; dropt=float(np.dot(apt-O,u))
            dt=dropt+b*46   # first bus pulls to the band's spot, the rest stack up behind it (north) along the aisle
            legs,tend=chain(tb,(belvo_e(-200,1150)+[GATE_C],ROAD,0),(lotC_in+[cpt(tN,30),cpt(tN-30,14),cpt(dt,14)],LOT,3))
            l2,bb=buslot_in(tend,[cpt(dt,14),cpt(0.703*14+10,14),(1360,-185),(1430,-225),GATE_D]+geb(-240,-1268)+busLotIn,leave=ready_time(i,cls,nm)+18)
            band_ready=ready_time(i,cls,nm)
            busdrop_board=bb['c']; dep=band_ready+14+b*0.4   # band walks to the bus lot, boards, buses leave via Gate E
            l3,_=chain(dep,(buslot_out(bb)+geb(-1268,-240)+geb(-240,404),ROAD,0)); l4=[]
            add('bus',f'{nm} bus {b+1}',legs+l2+l3+l4,extra={'band':nm})
        elif lot=='L':
            if nm=='Lakota West':   # buses stay in the lane behind the semis (south side, x 900-1125); band boards there
                tb=T(15,0)-5+1+b*0.6; dp=laneSpt(1120-b*44)
                legs,tend=chain(tb,(geb(404,-240)+[GATE_D,(1480,laneC(1480)),(1400,laneC(1400)),(dp[0]+50,laneS(dp[0]+50)+9),dp],ROAD,0))
                busdrop=dp; busdrop_board=dp; dep=ready_time(i,cls,nm)+4+b*0.4
                l3,_=chain(dep,([dp]+[laneSpt(x) for x in (dp[0]-48,834,720,640)]+[(606,-232),(597,-227),(573,-188),(516,-31),(437,141),(406,170),(402,250),GATE_B,(420,385)]+belvo_e(430,1529),ROAD,0))
                add('bus',f'{nm} bus {b+1}',legs+l3,extra={'band':nm})
            else:   # Kings / West Carrollton: drop beside the truck (south side of the lane, convoy westward), then out the lane -> Gate B -> bus lot
                dx=(1240 if nm=='Kings' else 1480)-b*44; dp=laneNpt(dx)   # north side: Kings west of its semi, West Carrollton east of the Lot C exit mouth
                legs,tend=chain(tb,(geb(404,-240)+[GATE_D,(1480,laneC(1480)),(dx+45,laneN(dx+45)-9),dp],ROAD,3))
                busdrop=dp
                l2,bb=buslot_in(tend,[dp,laneNpt(dx-10)]+[laneSpt(x) for x in (dx-48,834,720,640)]+[(606,-232),(597,-227),(573,-188),(516,-31),(437,141),(406,170),(402,250),GATE_B,(420,385)]+belvo_e(430,1529)+geb(404,-1268)+busLotIn,leave=ready_time(i,cls,nm)+18)
                busdrop_board=bb['c']; dep=ready_time(i,cls,nm)+14+b*0.4
                l3,_=chain(dep,(buslot_out(bb)+geb(-1268,-240)+geb(-240,404),ROAD,0))
                add('bus',f'{nm} bus {b+1}',legs+l2+l3,extra={'band':nm})
    # ---- band walking group ----
    if lot=='A': lotpt=lotA_rows.get(bay,(223,327) if bay=='LA1' else (223,223.5)); lotpt=(lotpt[0]+40,lotpt[1])
    elif lot=='B':
        lotpt=({'B1':80,'B2':185,'B3':80,'B4':185}[bay]+50, 93)
    elif lot=='C':
        bL=np.array(F['Lot C School Bus 2 ex'][0]); dC=np.array([math.cos(math.radians(58)),math.sin(math.radians(58))]); nC=np.array([-dC[1],dC[0]]); stepC=nC*13.5+dC*12.2
        CBi={'C2':-6.5,'C3':-3.5,'C4':-0.5,'C5':2.5}[bay]; lotpt=tuple(bL+stepC*CBi+dC*100) if bay!='C1' else (1290,205)
    else: lotpt={'Lakota West':laneNpt(1240),'Kings':laneSpt(1300),'West Carrollton':laneNpt(1448)}.get(nm,laneNpt(1240))
    size=max(6,int(14*ns+8*nb+5*nt+ (nbus*45)/40))
    students={'A':45,'AA':70,'AAA':95,'AAAA':150,'AAAAA':200,'EXH':120}[cls]
    if lot in('A','B'):
        toWU=F['Lot A Band Path To Warm Up A/B'] if lot=='A' else F['Lot B Path to Warmup A/B']
        toWU=[lotpt]+toWU
        wupt=(528,250) if wu=='A' else (650,262)
        toField=[wupt]+F['Warm up A/B to Band Entrance']
    elif lot=='C':
        toWU=[lotpt,cpt(0.703*105+230,105)]+F['Lot C path to Warmup C'][1:]
        wupt=(1045,287); toField=[wupt]+F['Warm Up C to Band Entrance']
    else:
        toWU=[lotpt,(1340,-205),(1375,-178),cpt(0.703*105-20,105),cpt(0.703*105+230,105)]+F['Lot C path to Warmup C'][1:]
        wupt=(1045,287); toField=[wupt]+F['Warm Up C to Band Entrance']
        exh=[lotpt]+[laneNpt(x) for x in (1150,1062,992,913,834)]+[(781,-205),(781,-344)]
        legs_exh=[(T(16,5),exh,WALK),(T(16,13),[(778,-349),(766,-372),(676,-420),(676,-540)],WALK),(T(16,25),[(676,-540),(676,-420),(766,-372),(778,-349)]+exh[::-1][1:],WALK)]
    back=F['Band Exit back to Lot A/B'] if lot in('A','B') else (F['Band Exit back to Lot A/B'][:10]+F['Band Exit back to Lot C'][1:] if lot=='C' else F['Band Exit back to Lot A/B'][:10]+F['Band Exit back to Lot C'][1:5])
    back=back+[lotpt]
    seating=SEAT
    if cls=='NEVER':
        legs=[(wus-10,toWU,WALK),(perf-8,toField,WALK),(perf-2,[(778,-349),(766,-372),(676,-420),(676,-540)],WALK),(perf+10,[(676,-540),(676,-690),(600,-712),(545,-719)],WALK),(perf+13,[(545,-719),(590,-745),(790,-748),(805,-700),seating],WALK)]
        legs+=[(AWARDS2+22+8,[seating,(840,-400),(781,-344),(781,-205),(800,-150)]+[laneNpt(x) for x in (900,1000)]+[laneSpt(1150)],WALK)]
        add('band',nm,legs,size=size,extra={'students':students,'cls':cls})
        continue
    if lot=='A' and bay!='LW' and busdrop: walk1=[busdrop,lotpt]
    elif lot in ('A','B') and busdrop and busdrop[0]>450: walk1=[busdrop,(487,81),(445,115),(406,148),(395,152),(385,160),(330,168),(328,197),(335,215),lotpt] if lot=='A' else [busdrop,(487,81),(445,115),(406,148),(395,152),(380,150),lotpt]
    elif lot=='B' and busdrop: walk1=[busdrop,lotpt]
    elif lot=='C': walk1=[cpt(dropt,14),lotpt]
    else: walk1=[lotpt,(lotpt[0]+15,lotpt[1])]
    legs=[(arrive+3,walk1,WALK)]+(legs_exh if (lot=='L' and nm=='Lakota West') else [])
    legs.append((wus-max(6,plen(toWU)/WALK),toWU,WALK))
    legs.append((min(wus+40,perf-2-plen(toField)/WALK),toField,WALK))
    legs.append((perf-2,[(778,-349),(766,-372),(676,-420),(676,-540)],WALK))          # take the field from the north end
    retrace=[(676,-540),(676,-420),(766,-372),(778,-349)]+toField[::-1][1:]+toWU[::-1][1:]   # out the way they came, same line back to the trucks
    legs.append((perf+10,retrace,WALK))
    t_back=perf+10+plen(retrace)/WALK
    tostands=[lotpt]+toWU[1:]+toField[1:]+[(840,-400),seating]
    legs.append((t_back+15,tostands,WALK))   # 15 min at the trucks, then to the visitor stands
    pick=ready_time(i,cls,nm)
    tobus=[seating,(830,-600),(870,-700)]+[p for p in F['Path From Bus Lot ( shuttle available )'] if p[1]<-700][::1]
    if nm in LAST3:   # trucks first, then buses
        legs.append((pick-27,[seating,(840,-400),(778,-349)]+toField[::-1][1:]+toWU[::-1][1:]+[lotpt],WALK))
        if busdrop_board and busdrop_board[1]<-1200: legs.append((pick-3,[lotpt]+toWU[1:]+toField[1:]+[(840,-400)]+tobus[1:]+[busdrop_board],WALK))
        else: legs.append((pick-3,[lotpt,(busdrop_board if busdrop_board else lotpt)],WALK))
    elif busdrop_board and busdrop_board[1]<-1200:   # bus is in the bus lot: walk there from the stands
        legs.append((pick-2,tobus+[busdrop_board],WALK))
    elif busdrop_board and busdrop_board[1]>60 and busdrop_board[0]>450:   # boarding on the Exit Only row: walk the Warm Up C corridor
        legs.append((pick-12,[seating,(840,-400),(781,-344),(781,-205),(594,-208),(565,-98),(471,75),busdrop_board],WALK))
    else:
        tgt=busdrop_board or lotpt
        legs.append((pick-12,[seating,(840,-400),(778,-349)]+toField[::-1][1:]+toWU[::-1][1:]+[tgt],WALK))
    add('band',nm,legs,size=size,extra={'students':students,'cls':cls})
    # ---- props / pit crew: trucks -> staging (as the previous band goes on) -> field -> off with the band -> trucks
    if cls!='HOST':
        if lot in ('A','B'):
            toStage=[lotpt,(75,-158),(298,-153),(405,-210),(600,-215),(781,-205),(781,-300),(670,-316)]; stage=(670,-316); field_in=[stage,(676,-380),(640,-470)]
        elif lot=='C':
            toStage=[lotpt,(1370,-175),(1300,-200),(1062,-154),(913,-154),(834,-179),(781,-205),(800,-300),(830,-400)]; stage=(830,-400); field_in=[stage,(770,-420),(712,-470)]
        else:
            toStage=[lotpt,(1300,-200),(1062,-154),(913,-154),(834,-179),(781,-205),(800,-300),(830,-400)]; stage=(830,-400); field_in=[stage,(770,-420),(712,-470)]
        back=(F['Band Exit back to Lot A/B'] if lot in('A','B') else F['Band Exit back to Lot A/B'][:10]+F['Band Exit back to Lot C'][1:])+[lotpt]
        plegs=[(perf-16-plen(toStage)/150,toStage,150),(perf-1,field_in,150),(perf+12,[field_in[-1]]+field_in[::-1][1:]+toStage[::-1][1:],150)]
        add('props',f'{nm} props',plegs,size={'A':8,'AA':9,'AAA':11,'AAAA':13,'AAAAA':15,'EXH':10}[cls],extra={'band':nm,'cls':cls})

# ---------------- bay outlines for the page ----------------
BAYPOLYS=[]
for nm,(rx,ry) in lotA_rows.items(): BAYPOLYS.append({'name':nm,'pts':[(rx-28,ry-9),(rx+76,ry-9),(rx+76,ry+9),(rx-28,ry+9)]})
for nm,(xa,y) in {'B1':(80,133),'B2':(185,133),'B3':(80,115),'B4':(185,115)}.items(): BAYPOLYS.append({'name':nm,'pts':[(xa,y-9),(xa+105,y-9),(xa+105,y+9),(xa,y+9)]})
for nm,(rx,ry) in {'LA1 (Lebanon, eve)':(223,327),'LA2 (Olentangy, eve)':(223,223.5)}.items(): BAYPOLYS.append({'name':nm,'pts':[(rx-80,ry-9),(rx+76,ry-9),(rx+76,ry+9),(rx-80,ry+9)]})
BAYPOLYS.append({'name':'bus pull-through','pts':[(80,162),(395,162),(395,180),(80,180)]})
BAYPOLYS.append({'name':'kids / staging','pts':[(80,142),(300,142),(300,162),(80,162)]})
BAYPOLYS.append({'name':'staging aisle','pts':[(80,80),(300,80),(300,106),(80,106)]})
BAYPOLYS.append({'name':'egress','pts':[(300,3),(430,3),(389,103),(409,120),(395,180),(300,180)]})
_bL=np.array(F['Lot C School Bus 2 ex'][0]); _dC=np.array([math.cos(math.radians(58)),math.sin(math.radians(58))]); _nC=np.array([-_dC[1],_dC[0]]); _st=_nC*13.5+_dC*12.2
for nm,k in {'C2':-6.5,'C3':-3.5,'C4':-0.5,'C5':2.5}.items():
    s0=_bL+_st*(k-1); s1=_bL+_st*(k+1); BAYPOLYS.append({'name':nm,'pts':[tuple(s0+_dC*(26)),tuple(s0+_dC*112),tuple(s1+_dC*112),tuple(s1+_dC*(26))]})
BAYPOLYS.append({'name':'Lot C bus lane (SW side)','pts':[tuple(_bL+_st*(-8)+_dC*(-28)),tuple(_bL+_st*(-8)+_dC*(0)),tuple(_bL+_st*6+_dC*(0)),tuple(_bL+_st*6+_dC*(-28))]})
BAYPOLYS.append({'name':'Kings semi (lane N side)','pts':[(1250,laneN(1250)-1),(1340,laneN(1340)-1),(1340,laneN(1340)-14),(1250,laneN(1250)-14)]})
BAYPOLYS.append({'name':'W.Carrollton box','pts':[(1430,laneS(1430)+2),(1470,laneS(1470)+2),(1470,laneS(1470)+14),(1430,laneS(1430)+14)]})
BAYPOLYS.append({'name':'Lakota West semis','pts':[(1140,laneS(1140)+2),(1330,laneS(1330)+2),(1330,laneS(1330)+16),(1140,laneS(1140)+16)]})
BAYPOLYS=[{'name':b['name'],'pts':[(float(x),float(y)) for x,y in b['pts']]} for b in BAYPOLYS]
# Miamisburg host band (performs 8:30): from school to field and back
legs=[(T(19,45),[(600,150),(471,75),(565,-98),(594,-208),(767,-208),(780,-267),(778,-349)],WALK),(T(20,28),[(778,-349),(766,-372),(676,-420),(676,-540)],WALK),(T(20,40),[(676,-540),(676,-690),(600,-712),(545,-719)],WALK),(T(20,43),[(545,-719),(520,-700),(520,-540)],WALK)]
add('band','Miamisburg (host)',legs,size=16,extra={'students':150,'cls':'HOST'})
# ---------------- static layers ----------------
static={'kml':{k:v for k,v in F.items()},
 'bays':{'lotA_rows':list(lotA_rows.values())},
 'bays':BAYPOLYS,'awards':[AWARDS1,AWARDS2],'posts':[[pickupX[i],laneN(pickupX[i])+6,i+1] for i in range(NSLOT)]+[[Eslot(k)[0],Eslot(k)[1],'E%d'%(k+1)] for k in range(9)]}
json.dump({'entities':entities,'static':static,'bands':[dict(zip(['name','cls','lot','bay','checkin','wu','wustart','perform','semis','boxes','trailers','buses'],b)) for b in bands]},open('out/anim.json','w'))
print(len(entities),'entities')
