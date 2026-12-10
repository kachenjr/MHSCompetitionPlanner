import cv2, numpy as np, math, json
F=json.load(open('data/kml.json')); o=json.load(open('base/ortho.json')); S,X0,Y0=o['S'],o['X0'],o['Y0']
M=cv2.imread('base/MHS_campus_ortho_clean.jpg'); ov=M.copy(); font=cv2.FONT_HERSHEY_SIMPLEX
def px(X,Y): return (int(round((X-X0)*S)),int(round((Y0-Y)*S)))
VEH=[]   # (name, corners, polygon-name) for audit
def inside(poly,pt):
    x,y=pt; n=len(poly); ins=False; j=n-1
    for i in range(n):
        xi,yi=poly[i]; xj,yj=poly[j]
        if (yi>y)!=(yj>y) and x<(xj-xi)*(y-yi)/(yj-yi)+xi: ins=not ins
        j=i
    return ins
def poly(pts,col,th=-1,layer=None):
    tgt=ov if layer is None else layer
    P=np.array([px(*p) for p in pts],np.int32); cv2.fillPoly(tgt,[P],col) if th<0 else cv2.polylines(tgt,[P],True,col,th)
def rect(X,Y,w,h,col,th=-1,layer=None): poly([(X,Y),(X+w,Y),(X+w,Y+h),(X,Y+h)],col,th,layer)
def rrect(c,ang,L,W,col,th=-1,nose=True,audit=None):
    a=math.radians(ang); d=np.array([math.cos(a),math.sin(a)]); n=np.array([-d[1],d[0]]); c=np.array(c,float)
    corners=[c+d*L/2+n*W/2, c+d*L/2-n*W/2, c-d*L/2-n*W/2, c-d*L/2+n*W/2]
    poly(corners,col,th)
    if nose: cv2.circle(ov,px(*(c+d*L/2)),3,(0,0,255),-1)
    if audit: VEH.append((audit[0],[tuple(q) for q in corners],audit[1]))
def label(X,Y,t,sz=0.7,col=(255,255,255),th=2):
    p=px(X,Y); cv2.putText(ov,t,p,font,sz,(0,0,0),th+3); cv2.putText(ov,t,p,font,sz,col,th)
def arrow(pts,col,th=4):
    P=[px(*p) for p in pts]
    for i in range(len(P)-1): cv2.arrowedLine(ov,P[i],P[i+1],col,th,tipLength=0.1 if i==len(P)-2 else 0.0001)
def liney(name,x):
    (x1,y1),(x2,y2)=F[name][0],F[name][1]; return y1+(y2-y1)*(x-x1)/(x2-x1)
def module(name,xa,xb,half=30.5): return [(xa,liney(name,xa)+half),(xb,liney(name,xb)+half),(xb,liney(name,xb)-half),(xa,liney(name,xa)-half)]
SEMI=(60,60,60); CAB=(40,40,200); BOX=(200,120,40); BUS=(0,200,255); RAMP=(0,165,255); TRL=(90,90,90)
def semi(c,ang,audit=None):
    a=math.radians(ang); d=np.array([math.cos(a),math.sin(a)]); c=np.array(c,float)
    rrect(c-d*10,ang,52,8.5,SEMI,nose=False,audit=audit); rrect(c+d*26,ang,20,8.5,CAB,nose=False,audit=audit)
def box(c,ang,audit=None): rrect(c,ang,26,8,BOX,nose=False,audit=audit)
def trailer(c,ang,audit=None):
    a=math.radians(ang); d=np.array([math.cos(a),math.sin(a)]); c=np.array(c,float)
    rrect(c-d*10,ang,24,7,TRL,nose=False,audit=audit); rrect(c+d*12,ang,20,7,CAB,nose=False,audit=audit)
def bus(c,ang,audit=None): rrect(c,ang,40,10,BUS,nose=True,audit=audit)
def audit():
    bad=0
    for name,corners,pn in VEH:
        P=F[pn] if isinstance(pn,str) else pn
        out=[q for q in corners if not inside(P,q)]
        if out: bad+=1; print('OUTSIDE',name,'of',pn if isinstance(pn,str) else 'custom',[(round(a),round(b)) for a,b in out])
    print('audit: vehicles',len(VEH),'with corners outside:',bad)
# lane geometry: north/south edge polylines of 'No Traffic Lane'
LN=F['No Traffic Lane']; north=sorted(LN[0:8],key=lambda p:p[0]); south=sorted(LN[8:17],key=lambda p:p[0])
def interp(pl,x):
    for (x1,y1),(x2,y2) in zip(pl,pl[1:]):
        if x1<=x<=x2: return y1+(y2-y1)*(x-x1)/(x2-x1)
    return pl[0][1] if x<pl[0][0] else pl[-1][1]
def laneN(x): return interp(north,x)
def laneS(x): return interp(south,x)
def laneC(x): return (laneN(x)+laneS(x))/2
