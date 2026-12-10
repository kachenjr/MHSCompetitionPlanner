"""Quick still frame of any plan JSON: python snap.py out/plan_x.json 17:30 out.png [xa xb ya yb]"""
import json, math, sys
from PIL import Image, ImageDraw, ImageFont
Image.MAX_IMAGE_PIXELS=None
sys.argv+=[]
d=json.load(open(sys.argv[1])); hh,mm=map(int,sys.argv[2].split(':')); t=(hh-10)*60+mm
XA,XB,YA,YB=(map(float,sys.argv[4:8]) if len(sys.argv)>=8 else (40,800,-300,400))
X0,Y0,S=-100,420,3; K=1600/(XB-XA)
base=Image.open('base/MHS_campus_ortho_clean.jpg').convert('RGB')
crop=base.crop((int((XA-X0)*S),int((Y0-YB)*S),int((XB-X0)*S),int((Y0-YA)*S))).resize((int((XB-XA)*K),int((YB-YA)*K)))
crop=Image.blend(crop,Image.new('RGB',crop.size,(25,25,25)),0.35).convert('RGBA')
P=lambda x,y:((x-XA)*K,(YB-y)*K)
f=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',max(10,int(K*4)))
fB=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',22)
def pos(e,t):
    L=e['legs']
    if t<L[0]['t0'] or t>L[-1]['t1']+0.01: return None
    cur=None
    for g in L:
        if t>=g['t0']: cur=g
        else: break
    p=cur['pts']; rev=math.pi if cur.get('rev') else 0
    if t>=cur['t1']:
        a=p[-2] if len(p)>1 else p[-1]; b=p[-1]; return b[0],b[1],math.atan2(b[1]-a[1],b[0]-a[0])+rev,False
    segs=[math.dist(p[i],p[i+1]) for i in range(len(p)-1)]; tot=sum(segs) or 1e-9; want=tot*(t-cur['t0'])/(cur['t1']-cur['t0']); acc=0
    for i,s in enumerate(segs):
        if acc+s>=want or i==len(segs)-1:
            fr=(want-acc)/s if s else 0; a,b=p[i],p[i+1]
            return a[0]+(b[0]-a[0])*fr,a[1]+(b[1]-a[1])*fr,math.atan2(b[1]-a[1],b[0]-a[0])+rev,True
        acc+=s
VEH={'semi':(72,8.5,(70,70,70)),'box':(26,8,(40,120,200)),'trailer':(44,7,(130,130,130)),'bus':(40,10,(250,200,0)),'car':(16,7,(200,60,200))}
ov=Image.new('RGBA',crop.size,(0,0,0,0)); D=ImageDraw.Draw(ov)
STY={'truck':((255,170,90,60),(255,170,90,255)),'spec':((80,150,255,55),(120,180,255,200)),'cone':((255,120,0,70),(255,120,0,255)),'bus':((255,220,0,70),(255,220,0,255))}
kml=d['static']['kml']
for nm in d['static'].get('paths',[]):
    if nm in kml and len(kml[nm])>1: D.line([P(*q) for q in kml[nm]],fill=(255,255,255,90),width=2)
for b in d['static']['bays']:
    fi,ol=STY.get(b['style'],STY['spec']); D.polygon([P(*q) for q in b['pts']],fill=fi,outline=ol)
for e in d['entities']:
    p=pos(e,t)
    if not p: continue
    if e['kind'] in('band','props'):
        r=math.sqrt(e.get('students',60))*0.9*K if e['kind']=='band' else 4*K
        X,Y=P(p[0],p[1]); D.ellipse((X-r,Y-r,X+r,Y+r),fill=(0,230,120,200) if e['kind']=='band' else (0,200,255,200))
        if e['kind']=='band': D.text((X,Y-r-2),e['name'],font=f,fill=(255,255,255),anchor='mb')
        continue
    k='bus' if e['kind']=='bus' else e.get('vkind','car'); L,W,c=VEH[k]
    if e['kind']=='car' and e.get('hc'): c=(0,220,255)
    if e['kind']=='car' and p[3]: c=(255,40,40)
    h=p[2]; cs,sn=math.cos(h),math.sin(h); ux,uy=cs*L/2,sn*L/2; vx,vy=-sn*W/2,cs*W/2; x,y=p[0],p[1]
    D.polygon([P(x+ux+vx,y+uy+vy),P(x+ux-vx,y+uy-vy),P(x-ux-vx,y-uy-vy),P(x-ux+vx,y-uy+vy)],fill=c+(255,),outline=(0,0,0,255))
im=Image.alpha_composite(crop,ov); DD=ImageDraw.Draw(im); DD.rectangle((0,0,im.size[0],34),fill=(10,10,10,230))
DD.text((10,5),f"{d['static']['scenario']}  {sys.argv[2]}   (red = moving spectator car, cyan = handicap, purple = parked)",font=fB,fill=(255,255,255))
im.convert('RGB').save(sys.argv[3]); print(sys.argv[3],im.size)
