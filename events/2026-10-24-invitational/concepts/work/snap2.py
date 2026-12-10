import json,math,numpy as np
from PIL import Image,ImageDraw,ImageFont
Image.MAX_IMAGE_PIXELS=None
F=json.load(open('/mnt/user-data/uploads/Band Competition Planning/pkg/data/kml.json'))
PL=json.load(open('plan2.json'))
base=Image.open('MHS_campus_ortho_clean.jpg').convert('RGB')
X0,Y0,S=-100,420,3; XA,XB,YA,YB=40,600,-200,30; K=2.6
crop=base.crop((int((XA-X0)*S),int((Y0-YB)*S),int((XB-X0)*S),int((Y0-YA)*S))).resize((int((XB-XA)*K),int((YB-YA)*K)),Image.LANCZOS)
crop=Image.blend(crop,Image.new('RGB',crop.size,(30,30,30)),0.3)
fB=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',20)
fM=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',14)
fS=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',13)
fT=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSansCondensed-Bold.ttf',12)
P=lambda x,y:((x-XA)*K,(YB-y)*K)
LEN={'semi':(72,8.5,(55,55,55)),'box':(26,8,(40,120,200)),'trailer':(44,7,(115,115,115))}
EARLY=(42,120,214); LATE=(235,104,52)
ROWS={'R1':((92,-62.),(522,-51.)),'R2':((93,-123.),(550,-112.))}
TEND={('R1','N'):425,('R1','S'):423,('R2','N'):445,('R2','S'):447}
def geom(r):
    a=np.array(ROWS[r][0],float);b=np.array(ROWS[r][1],float);u=(b-a)/np.linalg.norm(b-a);return a,u,np.array([-u[1],u[0]])
def frame(t,label):
    im=crop.copy().convert('RGBA'); ov=Image.new('RGBA',im.size,(0,0,0,0)); d=ImageDraw.Draw(ov)
    q=lambda p:[P(*x) for x in p]
    # spectator rows (Line 3 above, Spectator Line 2 below)
    d.polygon(q([(88,-15),(420,-15),(420,21),(88,21)]),fill=(70,150,255,70))
    if t>=448:
        a,u,n=geom('R1'); d.polygon(q([tuple(a+n*20),tuple(a+u*425+n*20),tuple(a+u*423-n*20),tuple(a-n*20)]),fill=(27,175,122,90),outline=(80,220,160,255),width=3)
    d.polygon(q([(93,-160),(300,-160),(300,-185),(93,-185)]),fill=(70,150,255,60))
    # bus drop zone along the lot-side curb of the southbound drive
    dz=[(500,-8),(540,-70),(560,-120),(568,-170)]
    d.line(q(dz),fill=(255,214,0,255),width=int(10*K*0.6))
    # truck row outline (both 20-ft strips)
    for r in ('R1','R2'):
      a,u,n=geom(r)
      for side,sg in (('N',1),('S',-1)):
        if r=='R1' and t>=448: continue
        te=TEND[(r,side)]; p0=a+u*te; p1=a+u*0
        d.polygon(q([tuple(p0),tuple(p0+n*20*sg),tuple(p1+n*20*sg),tuple(p1)]),outline=(255,200,120,255),width=2)
    for B in PL:
        if not (B['arr']<=t<B['dep']): continue
        sg=1 if B['side']=='N' else -1; te=TEND[(B['row'],B['side'])]; a,u,n=geom(B['row'])
        t0=te-B['a']; t1=te-B['b']   # along-row params (east, west)
        col=EARLY if B['cls'] in('A','AA') else LATE
        poly=[a+u*t0,a+u*t0+n*20*sg,a+u*t1+n*20*sg,a+u*t1]
        d.polygon(q([tuple(x) for x in poly]),fill=col+(70,),outline=col+(255,),width=3)
        # vehicles from the front
        pos=t0
        for k in B['kinds']:
            L,W,c=LEN[k]; cx=a+u*(pos-L/2)+n*10*sg
            cs=[cx+u*L/2+n*W/2,cx+u*L/2-n*W/2,cx-u*L/2-n*W/2,cx-u*L/2+n*W/2]
            d.polygon(q([tuple(x) for x in cs]),fill=c+(255,),outline=(255,255,255,255))
            if k=='semi':
                cab=[cx+u*L/2+n*W/2,cx+u*L/2-n*W/2,cx+u*(L/2-18)-n*W/2,cx+u*(L/2-18)+n*W/2]; d.polygon(q([tuple(x) for x in cab]),fill=(200,50,50,255))
            pos-=L+5
        # work space hatch
        w0=pos+5; w1=t1
        for s in np.arange(w1,w0,6):
            p_=a+u*s; d.line([P(*(p_)),P(*(p_+u*6+n*20*sg))],fill=(255,240,180,150),width=2) if s+6<=w0 else None
        mid=a+u*((w0+w1)/2)+n*10*sg
        X,Y=P(*mid); s=f"{B['band']}\n{B['arr_s']}–{B['dep_s']}"
        bb=d.multiline_textbbox((X,Y),s,font=fT,anchor='mm',align='center'); d.rectangle((bb[0]-3,bb[1]-2,bb[2]+3,bb[3]+2),fill=col+(235,)); d.multiline_text((X,Y),s,font=fT,fill=(255,255,255),anchor='mm',align='center')
    if t>=448: X,Y=P(130,-57); d.text((X,Y),'ROW 1 OPEN TO SPECTATORS (~94)',font=fB,fill=(200,255,225),anchor='lm')
    X,Y=P(130,-172); d.text((X,Y),'south rows — spectators',font=fM,fill=(200,225,255),anchor='lm')
    X,Y=P(548,-150); d.text((X,Y),'bus\ndrop',font=fM,fill=(255,225,60),anchor='rm')
    X,Y=P(120,12); d.text((X,Y),'Line 3 — spectators',font=fM,fill=(200,225,255),anchor='lm')
    X,Y=P(512,8); d.text((X,Y),'trucks exit → left',font=fM,fill=(255,130,130),anchor='rm')
    im=Image.alpha_composite(im,ov); D=ImageDraw.Draw(im); D.rectangle((0,0,im.size[0],36),fill=(15,15,15,235)); D.text((12,7),label,font=fB,fill=(255,255,255))
    return im
def lab(t):
    t=round(t); h=10+t//60; m=t%60; return f"{h if h<=12 else h-12}:{m:02d}"
for B in PL: B['arr_s']=lab(B['arr']); B['dep_s']=lab(B['dep'])
A=frame(210,'1:30 PM — Row 1: early-show bands (blue). Row 2 coned and empty until 4:30')
Bm=frame(420,'5:00 PM — peak: early bands still on Row 1, John Hardin + Waynesville on Row 2')
C=frame(405+120,'6:45 PM — Row 1 open to spectators; all late-show bands on Row 2 until ~9:20–9:46')
W,H=A.size; out=Image.new('RGBA',(W,H*3+20),(15,15,15,255)); out.paste(A,(0,0)); out.paste(Bm,(0,H+10)); out.paste(C,(0,2*H+20))
out.convert('RGB').save('/mnt/user-data/outputs/two_row_snapshots.png',optimize=True); print(out.size)
