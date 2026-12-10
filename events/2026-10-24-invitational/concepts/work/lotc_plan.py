import json,numpy as np,math
from PIL import Image,ImageDraw,ImageFont
Image.MAX_IMAGE_PIXELS=None
F=json.load(open('newkml2.json')); O=json.load(open('/mnt/user-data/uploads/Band Competition Planning/pkg/data/kml.json'))
poly=F['Lot C - Usable Space']['pts'][:-1]
u=np.array([0.28510647,-0.95849585]); n=np.array([0.95849585,0.28510647])
LANES={1:(1256,1276,321,526),2:(1276,1296,303,512),3:(1296,1316,285,497),4:(1316,1336,267,483),5:(1336,1356,250,406)}
T=lambda h,m:(h-10)*60+m
LEN={'semi':72,'box':26,'trailer':44}
EARLY=(42,120,214); LATE=(235,104,52)
plan={1:[('Madison',['box'],50,T(11,8),T(17,15),'early'),('West Carrollton*',['box'],50,T(12,51),T(17,18),'early')],
      2:[('Colerain',['semi'],50,T(12,8),T(17,16),'early')],
      3:[('Brookville',['box','trailer'],65,T(16,15),T(21,19),'late')],
      4:[('Carroll',['box'],65,T(17,0),T(21,24),'late')],
      5:[('Kings*',['semi'],65,T(18,0),T(21,28),'late')]}
CODE={'Madison':'MAD','West Carrollton*':'WC*','Colerain':'COL','Brookville':'BRK','Carroll':'CAR','Kings*':'KNG*'}
im=Image.open('MHS_campus_ortho_clean.jpg').convert('RGB')
X0,Y0,S=-100,420,3; XA,XB,YA,YB=1200,1520,-260,330; K=2.4
base=im.crop((int((XA-X0)*S),int((Y0-YB)*S),int((XB-X0)*S),int((Y0-YA)*S))).resize((int((XB-XA)*K),int((YB-YA)*K)),Image.LANCZOS)
base=Image.blend(base,Image.new('RGB',base.size,(25,25,25)),0.3).convert('RGBA')
P=lambda p:((p[0]-XA)*K,(YB-p[1])*K)
fB=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',17)
fT=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSansCondensed-Bold.ttf',12)
fS=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',12)
def lab(t):
    t=round(t); h=10+t//60; return f"{h if h<=12 else h-12}:{t%60:02d}"
pt=lambda s,w: tuple(u*s+n*w)
def frame(t,title):
    im=base.copy(); ov=Image.new('RGBA',im.size,(0,0,0,0)); d=ImageDraw.Draw(ov)
    d.polygon([P(p) for p in poly],outline=(255,150,40,255),width=3)
    for k,(w0,w1,s0,s1) in LANES.items():
        d.polygon([P(pt(s0,w0)),P(pt(s0,w1)),P(pt(s1,w1)),P(pt(s1,w0))],outline=(255,200,120,180),width=1)
        X,Y=P(pt(s1+8,(w0+w1)/2)); d.text((X,Y),f'L{k}',font=fT,fill=(255,220,150),anchor='mm')
    for k,bands in plan.items():
        w0,w1,s0,s1=LANES[k]; front=s1
        for nm,kinds,extra,arr,dep,cls in bands:
            L=sum(LEN[x] for x in kinds)+5*(len(kinds)-1)+extra
            if arr<=t<dep:
                col=EARLY if cls=='early' else LATE
                d.polygon([P(pt(front,w0)),P(pt(front,w1)),P(pt(front-L,w1)),P(pt(front-L,w0))],fill=col+(70,),outline=col+(255,),width=3)
                pos=front
                for v in kinds:
                    vl=LEN[v]; c=pt(pos-vl/2,(w0+w1)/2); W={'semi':8.5,'box':8,'trailer':7}[v]
                    cs=[np.array(c)+u*vl/2+n*W/2,np.array(c)+u*vl/2-n*W/2,np.array(c)-u*vl/2-n*W/2,np.array(c)-u*vl/2+n*W/2]
                    d.polygon([P(q) for q in cs],fill={'semi':(55,55,55),'box':(40,120,200),'trailer':(115,115,115)}[v]+(255,),outline=(255,255,255,255))
                    if v=='semi':
                        cab=[np.array(c)+u*vl/2+n*W/2,np.array(c)+u*vl/2-n*W/2,np.array(c)+u*(vl/2-18)-n*W/2,np.array(c)+u*(vl/2-18)+n*W/2]; d.polygon([P(q) for q in cab],fill=(200,50,50,255))
                    pos-=vl+5
                for sv in np.arange(front-L,pos,6): d.line([P(pt(sv,w0)),P(pt(sv+6,w1))],fill=(255,240,180,140),width=2)
                X,Y=P(pt((pos+front-L)/2,(w0+w1)/2)); s=CODE[nm]
                bb=d.multiline_textbbox((X,Y),s,font=fT,anchor='mm',align='center'); d.rectangle((bb[0]-3,bb[1]-2,bb[2]+3,bb[3]+2),fill=col+(235,)); d.multiline_text((X,Y),s,font=fT,fill=(255,255,255),anchor='mm',align='center')
            front-=L
    # arrows: in from north, out SE to exit
    def arrow(pts,col):
        Q=[P(p) for p in pts]; d.line(Q,fill=col,width=5); a,b=Q[-2],Q[-1]; ang=math.atan2(b[1]-a[1],b[0]-a[0]); sz=14
        d.polygon([b,(b[0]-sz*math.cos(ang-.45),b[1]-sz*math.sin(ang-.45)),(b[0]-sz*math.cos(ang+.45),b[1]-sz*math.sin(ang+.45))],fill=col)
    arrow([(1300,300),(1338,215),(1352,175),(1350,150)],(255,170,40,255))
    arrow([(1385,-110),(1395,-160),(1430,-210),(1490,-236)],(255,60,60,255))
    X,Y=P((1360,260)); d.text((X,Y),'trucks in\n(Gate C)',font=fS,fill=(255,190,90))
    X,Y=P((1440,-160)); d.text((X,Y),'out → Gate D',font=fS,fill=(255,120,120))
    out=Image.alpha_composite(im,ov); D=ImageDraw.Draw(out); D.rectangle((0,0,out.size[0],30),fill=(10,10,10,235)); D.text((8,6),title,font=fB,fill=(255,255,255))
    return out
A=frame(T(13,30),'1:30 PM — early bands'); B=frame(T(16,45),'4:45 PM — handoff'); C=frame(T(18,30),'6:30 PM — late bands')
W,H=A.size; o=Image.new('RGBA',(W*3+20,H+150),(12,12,12,255)); o.paste(A,(0,0)); o.paste(B,(W+10,0)); o.paste(C,(2*W+20,0))
D=ImageDraw.Draw(o); D.text((10,H+10),'Lot C sliced into five 20-ft lanes along the lot (L1 west … L5 east), trucks nose south, fill from the south end, pull forward out the SE edge to the exit.',font=fS,fill=(230,230,230))
D.text((10,H+32),'Bays = vehicles + 50 ft (early) / + 65 ft (late). * = moved here from the lane behind the school (optional). Blue = early show, orange = late show.',font=fS,fill=(230,230,230))
rows=[]
for k,b in plan.items():
    for nm,kinds,e,arr,dep,cls in b: rows.append((k,nm,kinds,e,arr,dep,cls))
for i,(k,nm,kinds,e,arr,dep,cls) in enumerate(rows):
    x=10+(i%3)*760; y=H+60+(i//3)*28; col=EARLY if cls=='early' else LATE
    D.rectangle((x,y,x+16,y+16),fill=col); L=sum(LEN[v] for v in kinds)+5*(len(kinds)-1)+e
    D.text((x+24,y),f"L{k}  {CODE[nm]:5s} {nm}: in {lab(arr)}, out {lab(dep)}  ({'+'.join(kinds)}, {L}-ft bay)",font=fS,fill=(235,235,235))
o.convert('RGB').save('/mnt/user-data/outputs/lot_c_bays.png',optimize=True); print(o.size)
for k,b in plan.items():
    used=sum(sum(LEN[x] for x in kinds)+5*(len(kinds)-1)+e for _,kinds,e,*_ in b); w0,w1,s0,s1=LANES[k]; print('L',k,'used',used,'of',s1-s0)
