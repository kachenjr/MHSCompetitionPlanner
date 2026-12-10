"""One map per band: truck arrival + bay, bus drop-off + where the buses go, where the band boards at the end (and the bus route back if any).
Output: out/band_maps/<band>.png  (python bandmaps.py)"""
import json, math, os, cv2, numpy as np
d=json.load(open('out/anim.json')); o=json.load(open('base/ortho.json')); S,X0,Y0=o['S'],o['X0'],o['Y0']
base=cv2.imread('base/MHS_campus_ortho_clean.jpg')
px=lambda X,Y:(int(round((X-X0)*S)),int(round((Y0-Y)*S)))
def tfmt(t): h=10+int(t//60); m=int(t%60); return f"{((h+11)%12)+1}:{m:02d} {'AM' if h<12 else 'PM'}"
font=cv2.FONT_HERSHEY_SIMPLEX
VEH={'semi':(72,8.5,(60,60,60)),'box':(26,8,(200,120,40)),'trailer':(44,7,(90,90,90)),'bus':(40,10,(0,200,255))}
def rrect(im,c,ang,L,W,col):
    a=math.radians(ang); dv=np.array([math.cos(a),math.sin(a)]); nv=np.array([-dv[1],dv[0]]); c=np.array(c,float)
    P=np.array([px(*(c+dv*L/2+nv*W/2)),px(*(c+dv*L/2-nv*W/2)),px(*(c-dv*L/2-nv*W/2)),px(*(c-dv*L/2+nv*W/2))],np.int32)
    cv2.fillPoly(im,[P],col); cv2.polylines(im,[P],True,(0,0,0),2)
def route(im,pts,col,th=10,dash=False):
    P=[px(*p) for p in pts]
    for i in range(len(P)-1):
        if dash and i%2: continue
        cv2.line(im,P[i],P[i+1],(0,0,0),th+4,cv2.LINE_AA); cv2.line(im,P[i],P[i+1],col,th,cv2.LINE_AA)
    cv2.circle(im,P[-1],12,col,-1); cv2.circle(im,P[-1],12,(0,0,0),2)
def label(im,p,t,sz=1.0,col=(255,255,255)):
    q=px(*p); cv2.putText(im,t,q,font,sz,(0,0,0),6); cv2.putText(im,t,q,font,sz,col,2)
def heading(leg,rev=False):
    p=leg['pts']; a,b=p[-2],p[-1]; h=math.degrees(math.atan2(b[1]-a[1],b[0]-a[0])); return h+(180 if leg.get('rev') else 0)
bands=[b for b in d['bands'] if b['name']!='Miamisburg (host)']
os.makedirs('out/band_maps',exist_ok=True)
for b in bands:
    nm=b['name']; ents=[e for e in d['entities'] if e.get('band')==nm or (e['kind']=='band' and e['name']==nm)]
    trucks=[e for e in ents if e['kind']=='truck']; buses=[e for e in ents if e['kind']=='bus']; band=[e for e in ents if e['kind']=='band'][0]
    im=base.copy(); allpts=[]
    # bay outlines
    for bay in d['static']['bays']:
        P=np.array([px(*p) for p in bay['pts']],np.int32); col=(0,255,255) if bay['name']==b['bay'] else (255,255,255)
        cv2.polylines(im,[P],True,col,4 if bay['name']==b['bay'] else 2)
    # trucks: arrival route (legs 0..park) in yellow, parked vehicle drawn
    for e in trucks:
        inlegs=[l for l in e['legs'] if l['t0']<b['checkin']+30]; pts=[]
        for l in inlegs: pts+= l['pts'] if not pts else l['pts'][1:]
        pts=[p for p in pts if -300<p[0]<1700]; route(im,pts,(0,255,255)); allpts+=pts
        last=inlegs[-1]; L,W,col=VEH[e['vkind']]; rrect(im,last['pts'][-1],e.get('ang',heading(last)),L,W,col)
    # buses: arrival/drop (cyan), then to parking (white), evening return (magenta)
    for k,e in enumerate(buses):
        legs=e['legs']; inl=[l for l in legs if l['t0']<b['checkin']+30]
        pts=[]
        for l in inl: pts+= l['pts'] if not pts else l['pts'][1:]
        pts=[p for p in pts if -300<p[0]<1700]
        if k==0: route(im,pts,(255,200,0)); allpts+=pts
        park=inl[-1]; L,W,col=VEH['bus']; rrect(im,park['pts'][-1],heading(park),L,W,col)
        later=[l for l in legs if l['t0']>=b['checkin']+30]
        if k==0 and len(later)>=2:   # a return trip exists: show where it ends up (the pickup spot)
            ret=later[0]; rp=[p for p in ret['pts'] if -300<p[0]<1700]; route(im,rp,(255,0,255),5,dash=True); allpts+=rp[-40:]
            rrect(im,ret['pts'][-1],heading(ret),L,W,(255,0,255))
    # band: boarding walk after awards (orange) = last leg
    bl=band['legs'][-1]; route(im,bl['pts'],(0,140,255),5); allpts+=bl['pts']
    # ---- panel A: the lot (trucks + bus drop) at full resolution
    lotpts=[]
    for e in trucks: lotpts.append(e['legs'][min(2,len(e['legs'])-1)]['pts'][-1]) if len(e['legs'])>1 else None
    lotpts=[p for e in trucks for l in e['legs'][:3] for p in l['pts'] if (-120<p[1]<400 and 40<p[0]<480) or (-250<p[1]<300 and 1150<p[0]<1520) or (-280<p[1]<-100 and 1050<p[0]<1500)]
    if not lotpts: lotpts=[d['static']['bays'][0]['pts'][0]]
    for e in buses[:1]:
        inl=[l for l in e['legs'] if l['t0']<b['checkin']+30]; dp=inl[-1]['pts'][-1]
        if dp[1]>-150 or dp[0]>1000: lotpts.append(dp)
    xs=[px(*p)[0] for p in lotpts]; ys=[px(*p)[1] for p in lotpts]
    x1,x2=max(0,min(xs)-250),min(im.shape[1],max(xs)+250); y1,y2=max(0,min(ys)-250),min(im.shape[0],max(ys)+250)
    A=im[y1:y2,x1:x2].copy(); A=cv2.resize(A,None,fx=min(1.0,1300/A.shape[1]),fy=min(1.0,1300/A.shape[1]),interpolation=cv2.INTER_AREA)
    # ---- panel B: whole campus with the bus parking + end-of-night routes
    B=cv2.resize(im,None,fx=0.33,fy=0.33,interpolation=cv2.INTER_AREA)
    H=max(A.shape[0],B.shape[0]); A=cv2.copyMakeBorder(A,0,H-A.shape[0],0,0,cv2.BORDER_CONSTANT,value=(20,20,20)); B=cv2.copyMakeBorder(B,0,H-B.shape[0],0,0,cv2.BORDER_CONSTANT,value=(20,20,20))
    cv2.putText(A,'ARRIVAL: trucks (yellow) + bus drop-off (blue)',(14,36),font,1.0,(0,0,0),6); cv2.putText(A,'ARRIVAL: trucks (yellow) + bus drop-off (blue)',(14,36),font,1.0,(255,255,255),2)
    cv2.putText(B,'BUSES: where they park (white bus) + END OF NIGHT (orange walk, magenta bus)',(14,36),font,0.8,(0,0,0),6); cv2.putText(B,'BUSES: where they park (white bus) + END OF NIGHT (orange walk, magenta bus)',(14,36),font,0.8,(255,255,255),2)
    crop=np.hstack([A,np.full((H,12,3),20,np.uint8),B])
    lines=[f"{nm}  -  Class {b['cls']}  -  check-in {tfmt(b['checkin'])}  -  warm-up {b['wu']} {tfmt(b['wustart'])}  -  perform {tfmt(b['perform'])}",
           f"TRUCKS (yellow): arrive {tfmt(b['checkin']-15)} via {'Gate C' if b['lot']=='C' else 'Gate D' if b['lot']=='L' else 'Gate A'} -> bay {b['bay']} (outlined in yellow). First vehicle pulls to the far end. Pull-through exit.",
           f"BUSES (blue): {b['buses']} bus(es) follow the trucks in; drop at the point shown, then go where the white bus is parked (right panel).",
           f"END OF NIGHT: band walks from the visitor stands (orange) to the bus shown (magenta if the buses come back); depart ~{tfmt(band['legs'][-1]['t1']+3)}."]
    pad=np.full((170,crop.shape[1],3),20,np.uint8)
    for i,t in enumerate(lines): cv2.putText(pad,t,(16,40+i*38),font,1.0,(255,255,255),2)
    out=np.vstack([pad,crop]); sc=min(1.0,2600/out.shape[1]); out=cv2.resize(out,None,fx=sc,fy=sc,interpolation=cv2.INTER_AREA)
    fn='out/band_maps/'+nm.replace(' ','_').replace('/','-')+'.png'; cv2.imwrite(fn,out); print(fn,out.shape)
