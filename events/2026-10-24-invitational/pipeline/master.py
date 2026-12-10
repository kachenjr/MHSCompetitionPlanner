from plan import *
ML=F['Main Lot ( Truck B and Spectator']
L3=lambda x: liney('Truck Lot B Line 3',x)
# ---------- shading
layer=ov.copy()
for nm,xa,xb in [('Spectator Line 1',92,522),('Spectator Line 2',93,550),('Spectator Line 3',69,299)]: poly(module(nm,xa,xb),(80,220,80),layer=layer)

poly(module('Spectator Line 4',354,457),(80,220,80),layer=layer); poly(module('Spectator Line 4',457,560),(255,120,0),layer=layer); poly(module('Spectator Line 5',418,596),(255,120,0),layer=layer)
poly([(42,83),(60,83),(67,-133),(48,-133)],(80,220,80),layer=layer)
# truck area: Lot A, Lot B down to Line 3, Lot C
poly([(80,62),(430,20),(390,103),(389,120),(395,180),(80,180)],(0,190,255),layer=layer)
poly([(91,62),(422,62),(422,L3(422)-18),(91,L3(91)-18)],(80,220,80),layer=layer)
poly(F['Truck Lot A'],(0,190,255),layer=layer); poly(F['Lot C'],(0,190,255),layer=layer)
cv2.addWeighted(layer,0.45,ov,0.55,0,ov)
# ---------- Lot A
lotA=[('A1 Franklin (semi)','semi',False),('A2 Nat. Trail (1 bus)','trl',True),('A3 Alter (1 bus)','box',True),('A4 Grant Co.','boxtrl',False),('A5 Butler','boxtrl',False),('A6 Grove City','box',False),('A7 Mason Co.','box',False),('A8 Taylor','boxtrl',False)]
k=0
for ly in [223.5,267,285,327]:
    for rear in (119,223):
        nm,kind,withbus=lotA[k]; k+=1; au=(nm,'Truck Lot A')
        rect(rear-28,ly-9,28,18,RAMP,2)
        if kind=='semi': semi((rear+36,ly),0,au)
        elif kind=='box': box((rear+13,ly-4),0,au)
        elif kind=='boxtrl': box((rear+13,ly-4),0,au); trailer((rear+42,ly+5),0,au)
        else: trailer((rear+22,ly),0,au)
        if withbus: bus((rear+54,ly+4),0,au)
        label(rear-26,{223.5:ly+16,267:ly-12,285:ly+16,327:ly+16}[ly],nm,0.55)
poly([(320,214),(351,214),(351,335),(320,335)],(0,0,255),2)
label(85,345,'RULE: first vehicle into a row pulls to the FAR end. Lot A is free after ~5:20 (evening overflow parking if needed).',0.55,(255,255,0))
# ---------- Lot B (evening-light): pull-through 162-180 | kids aisle 142-162 | Line 1 north row: B2 Piqua east / B1 Fairborn west | Line 1 south row: B4 John Hardin east / B3 Waynesville west
# | staging aisle 80-106 | Line 2 north row coned (faces the staging aisle) | spectators from Line 2 south row down. Lebanon + Olentangy use Lot A after 5:20.
for xa,tag,kind,y in [(185,'B2 Piqua 4:40 (semi)','semi',133),(80,'B1 Fairborn 4:55 (semi)','semi',133),(185,'B4 John Hardin 3:55 (semi)','semi',115),(80,'B3 Waynesville 4:10 (box+trailer)','aaa',115)]:
    poly([(xa,y-9),(xa+105,y-9),(xa+105,y+9),(xa,y+9)],(0,0,0),2)
    if kind=='aaa': box((xa+92,y),0,(tag,ML)); trailer((xa+59,y),0,(tag,ML)); rrect((xa+22,y),0,24,14,RAMP,2,nose=False)
    else: semi((xa+69,y),0,(tag,ML)); rrect((xa+16,y),0,28,14,RAMP,2,nose=False)
    label(xa+2,y-12 if y==115 else y+14,tag,0.42)
poly([(80,162),(395,162),(395,180),(80,180)],(0,255,255),2); label(90,170,'BUS PULL-THROUGH (old edge stall row): AAA/AAAA drop-off -> gap -> bus lot',0.45,(0,255,255))
poly([(80,142),(300,142),(300,162),(80,162)],(0,0,0),1); label(140,150,'kids / staging (unmarked aisle)',0.45)
poly([(80,80),(300,80),(300,106),(80,106)],(0,0,0),1); label(140,90,'STAGING AISLE (25 ft)',0.45)
poly([(91,62),(385,62),(385,80),(91,80)],(0,0,255),2); label(100,66,'Line 2 north row coned off (faces the staging aisle)',0.42,(0,0,255))
poly([(300,62),(430,20),(389,103),(409,120),(395,180),(300,180)],(0,0,255),2); label(302,70,'EGRESS WEDGE',0.5,(0,0,255))
arrow([(292,133),(335,138),(380,145),(395,152),(406,170),(402,250),(411,340)],(0,0,255),4); label(300,195,'trucks exit through the wedge and the gap to Gate B',0.5,(0,0,255))
poly(F['Handicap Parking'],(255,120,0),2); label(395,112,'handicap (curbed)',0.45,(255,120,0))
label(95,247,'Lot A buses: drop in the painted aisles beside the trucks, pull through the connector; early bands park on the Exit Only row, later bands go to the bus lot',0.42,(0,255,255))
# Lot A evening: Lebanon (row 327 east) and Olentangy (row 223.5 east, box behind)
for (rx,ry,tag) in [(223,327,'LA1 Lebanon 5:25 (semi) - after Lot A clears ~5:20'),(223,223.5,'LA2 Olentangy 5:40 (semi, box behind)')]:
    poly([(rx-80,ry-9),(rx+76,ry-9),(rx+76,ry+9),(rx-80,ry+9)],(255,255,0),2); label(rx-78,ry+14 if ry>300 else ry-12,tag,0.45,(255,255,0))
# ---------- Lot C: angled 2-line bays on the bus striping with a 1-line egress strip between (last year's pattern); C1 = entrance road (box truck only)
O=np.array([1340.0,-188.0]); u=np.array([-0.261,0.964]); u=u/np.linalg.norm(u); mN=np.array([u[1],-u[0]])
if np.dot(mN,np.array([92,111]))<0: mN=-mN
def cpt(t,w): return tuple((O+u*t+mN*w).tolist())
bL=np.array(F['Lot C School Bus 2 ex'][0]); dC=np.array([math.cos(math.radians(58)),math.sin(math.radians(58))]); nC=np.array([-dC[1],dC[0]]); stepC=nC*13.5+dC*12.2
baysC=[(-6.5,'C2 Colerain 12:25 (semi)','semi'),(-3.5,'C3 Madison 11:25 (box)','box'),(-0.5,'C4 Brookville 3:40 (box+trailer)','box'),(2.5,'C5 Carroll 4:25 (box)','box')]
for k,nm,kind in baysC:
    s0=bL+stepC*(k-1); s1=bL+stepC*(k+1); poly([s0+dC*(26),s0+dC*112,s1+dC*112,s1+dC*(26)],(0,0,0),2)
    sl=bL+stepC*(k-0.5)
    if kind=='semi': semi(sl+dC*64,58+180,(nm,'Lot C')); rrect(sl+dC*103,58,26,16,RAMP,2,nose=False)
    else: box(sl+dC*41,58+180,(nm,'Lot C')); rrect(sl+dC*66,58,22,16,RAMP,2,nose=False)
    lab=sl+dC*36+nC*4; label(lab[0],lab[1],nm,0.5)
    e0=bL+stepC*(k+1); e1=bL+stepC*(k+2)
    if k<2: layer=ov.copy(); poly([e0+dC*(26),e0+dC*112,e1+dC*112,e1+dC*(26)],(80,220,80),layer=layer); cv2.addWeighted(layer,0.4,ov,0.6,0,ov); lab=e0+dC*40+nC*4; label(lab[0],lab[1],'egress',0.45,(0,0,0))

p=cpt(250,-30); label(p[0],p[1],'LOT C: bus lane along the SW side in front of the truck noses (buses never pass behind the trucks); trucks enter from the NE aisle, nose 28 ft off the curb.',0.45,(255,255,0))
layer=ov.copy(); poly([cpt(0.703*14-10,0),cpt(0.703*14+235,0),cpt(0.703*28+235,28),cpt(0.703*28-10,28)],(0,255,255),layer=layer); cv2.addWeighted(layer,0.3,ov,0.7,0,ov)
arrow([cpt(300,30),cpt(235,14),cpt(40,14),cpt(0,20)],(0,255,255),3); label(*cpt(120,20),'BUS LANE',0.45,(0,255,255))
arrow([cpt(300,105),cpt(240,118),cpt(60,118)],(0,255,255),2)
# ---------- No Traffic lane (one-way westbound from Gate D): LW semis east end, LW buses next, pickup zone west
def lane_ang(cx): return math.degrees(math.atan2(laneS(cx+20)-laneS(cx-20),40))
def lane_pt(cx,off):
    a=math.radians(lane_ang(cx)); n=np.array([-math.sin(a),math.cos(a)]); return np.array([cx,laneS(cx)])+n*off
def lane_ptN(cx,off):
    a=math.radians(lane_ang(cx)); n=np.array([-math.sin(a),math.cos(a)]); return np.array([cx,laneN(cx)])-n*off
semi(lane_pt(1290,7),lane_ang(1290)+180,('LW semi 1','No Traffic Lane')); semi(lane_pt(1190,7),lane_ang(1190)+180,('LW semi 2','No Traffic Lane')); semi(lane_ptN(1300,7),lane_ang(1300)+180,('Kings semi','No Traffic Lane')); box(lane_pt(1448,6),lane_ang(1448)+180,('WC box','No Traffic Lane')); label(1250,laneN(1250)+26,'Kings 5:25: semi on the NORTH side; buses drop west of it, then bus lot',0.45); label(1420,laneS(1420)-8,'W.Carrollton 1:10 box truck (east of the Lot C exit mouth)',0.4); rrect(lane_pt(1340,7),lane_ang(1290)+180,22,10,RAMP,2,nose=False); rrect(lane_pt(1240,7),lane_ang(1190)+180,22,10,RAMP,2,nose=False)
label(1150,laneN(1150)+12,'LAKOTA WEST (one group, arrives ~3:00): 2 semis here all day; 6 buses in the bus lot. Lot C traffic exits east to Gate D.',0.5)
for i in range(7):
    cx=1350-i*44; rrect(lane_ptN(cx,7),lane_ang(cx)+180,40,10,(255,255,255),1,nose=False,audit=('pickup slot','No Traffic Lane'))
label(1000,laneN(1000)+12,'PICKUP ZONE: NORTH side (sidewalk/grass), west of Lot C, 7 buses at a time, doors to the curb. Other buses pass on the south side.',0.5)
BE=F['Band Entrance']; bx0=min(p[0] for p in BE); bx1=max(p[0] for p in BE)
poly([(bx0,laneN(bx0)+3),(bx1,laneN(bx1)+3),(bx1,laneS(bx1)-3),(bx0,laneS(bx0)-3)],(0,0,255),3); poly(BE,(0,0,255),3); label(bx0,laneN(bx0)+16,'KEEP CLEAR: band crossing to Band Entrance (10 MPH zone)',0.5,(0,0,255))
arrow([(1530,-250),(1500,-240),(1440,-228)],(255,255,255),3); label(1505,-275,'Gate D in',0.5)
# ---------- bus lot: reverse-angle 45 deg; double-stacked (nose-to-tail) where the lot is >= 85 ft deep (x >= 850); single row west; far west end = overflow cars
BL=F['Bus Lot']; bot=[(531,-1321),(774,-1342),(1144,-1333),(1158,-1266)]
def edge_y(x,pts):
    pts=sorted(pts)
    for (x1,y1),(x2,y2) in zip(pts,pts[1:]):
        if x1<=x<=x2: return y1+(y2-y1)*(x-x1)/(x2-x1)
    return pts[0][1] if x<pts[0][0] else pts[-1][1]
nb=0
for x in np.arange(920,1150,14.5):
    bus((x-13,edge_y(x,bot)+19),45,('buslot bus','Bus Lot')); bus((x-13-28.5,edge_y(x,bot)+19+28.5),45,('buslot bus2','Bus Lot')); nb+=2
for x in np.arange(760,920,14.5): bus((x-13,edge_y(x,bot)+22),45,('buslot bus','Bus Lot')); nb+=1
layer=ov.copy(); poly([(531,-1321),(531,-1264),(760,-1267),(760,-1342)],(80,220,80),layer=layer); cv2.addWeighted(layer,0.45,ov,0.55,0,ov)
label(540,-1232,f'BUS LOT: {nb} bays for 42 buses (Lot C afternoon 7 + AAA 11 + AAAA 21 + LW football ~3) - double-stacked (same school nose-to-tail) east, single row west; west end (green) = overflow cars',0.55)
# ---------- flows
arrow([(70,380),(70,120)],(0,255,255)); label(20,392,'Gate A: trucks + buses',0.55,(0,255,255))
arrow([(70,246),(90,246),(300,246),(335,246),(335,215),(328,197),(330,168),(385,160),(406,170),(411,340)],(0,255,255),3)
arrow([(1175,380),(1200,300),(1290,240),(1345,185),(1380,110),(1400,0),(1395,-120),(1360,-185)],(0,255,255),3); label(1180,395,'Gate C: Lot C trucks, then buses',0.55,(0,255,255))
arrow([(1440,-1260),(1300,-1262),(1180,-1270)],(255,255,255),3)
audit()
x1,y1=px(0,420); x2,y2=px(1620,-1400); crop=ov[max(0,y1):y2,max(0,x1):x2]
leg=['TRUCKS: Lot A = 8 small (A/AA), then Lebanon + Olentangy after 5:20 | Lot B = Line 1 module only (4 bays) + egress wedge | Lot C = 4 angled bays (C2-C5) + egress strips, bus lane on the SW side | Lane: Lakota West 2 semis, Kings semi, W.Carrollton box',
     'BUSES: drop at the trucks; 5 early Lot A bands + Lebanon/Olentangy on the Exit Only row; Lakota West in the lane; everyone else in the bus lot (peak 30 of 38) and the band WALKS there after awards',
     'Green = spectator (starts at Line 3 south row), blue = handicap (Lines 4-5), orange = ramp/prop zones. Grey/red = semi, brown = box truck, yellow = bus']
for i,t in enumerate(leg):
    cv2.putText(crop,t,(15,32+i*34),font,0.75,(0,0,0),5); cv2.putText(crop,t,(15,32+i*34),font,0.75,(255,255,255),2)
cv2.imwrite('out/master_parking_plan.png',crop)


