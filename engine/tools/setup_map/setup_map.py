"""Setup map: tables (T#) and signs (S#) as labeled dots on the campus aerial, no key needed.
   python3 tools/setup_map/setup_map.py [tasks.json] [out_dir]
   tasks.json = [{id, kind: table|sign, title, at:[x,y]}] in site coordinates (exported from internal/src/data/setupTasks.ts).
   Sign labels (S1..) are in the LABEL dict below: Miamisburg-specific, edit per event."""
import json, math
from PIL import Image, ImageDraw, ImageFont
Image.MAX_IMAGE_PIXELS=None
import os, sys
ROOT=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','..')
SP=(sys.argv[2] if len(sys.argv)>2 else '.').rstrip('/')+'/'
TASKS=sys.argv[1] if len(sys.argv)>1 else os.path.join(os.path.dirname(os.path.abspath(__file__)),'tasks.json')
T=[t for t in json.load(open(TASKS)) if t['kind'] in ('table','sign')]
SHORT={'T1':'Volunteer check-in table + canopy','T2':'Director check-in table (A/B)','T3':'Director check-in table (Lot C)','T4':'Water tables (2)',
 'T5':'Fan Favorite + Bake Sale tables (2)','T6':'Split the Pot table','T7':'Trophy table','T8':'T-shirt tables (2, NWD Ink)',
 'S1':'TRUCKS & BUSES A & B','S2':'TRUCKS & BUSES C','S3':'SPECTATOR PARKING','S4':'BUS PARKING','S5':'NO ENTRY / EXIT ONLY',
 'S6':'DO NOT ENTER','S7':'DO NOT ENTER','S8':'DO NOT ENTER','S9':'WARM UP A','S10':'WARM UP B','S11':'WARM UP C','S12':'VOLUNTEER CHECK IN',
 'S13':'DIRECTOR CHECK IN','S14':'DIRECTOR CHECK IN','S15':'DIRECTOR HOSPITALITY →','S16':'ADMISSIONS','S17':'BAKE SALE & FAN FAVORITE →',
 'S18':'LOT FULL (staged)','S19':'OVERFLOW PARKING (staged)','S20':'OVERFLOW PARKING (staged)'}
im=Image.open(os.path.join(ROOT,'..','school','base','MHS_campus_ortho_clean.jpg')).convert('RGB')
S=3.0; X0=-100; Y0=420
_F=next((f for f in ('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf','/System/Library/Fonts/Supplemental/Arial Bold.ttf') if os.path.exists(f)),None)
B=lambda n:ImageFont.truetype(_F,n) if _F else ImageFont.load_default(n)
COL={'table':(255,140,0),'sign':(30,140,255)}
groups={}
for t in T:
    k=(round(t['at'][0]/6),round(t['at'][1]/6)); groups.setdefault(k,[]).append(t)
def panel(name,xa,xb,ya,yb,width,title,r=13,fs=15):
    c=im.crop((int((xa-X0)*S),int((Y0-yb)*S),int((xb-X0)*S),int((Y0-ya)*S)))
    z=width/c.width; c=c.resize((width,int(c.height*z)),Image.LANCZOS); d=ImageDraw.Draw(c,'RGBA')
    X=lambda x:((x-X0)*S-int((xa-X0)*S))*z; Y=lambda y:((Y0-y)*S-int((Y0-yb)*S))*z
    PLACED=[]
    for g in sorted(groups.values(), key=lambda g:(-g[0]['at'][1], g[0]['at'][0])):
        x,y=g[0]['at']
        if not(xa<=x<=xb and ya<=y<=yb): continue
        lines=[SHORT.get(t['id'],t['title']) for t in g]; col=COL[g[0]['kind']]
        cx,cy=X(x),Y(y)
        d.ellipse([cx-r,cy-r,cx+r,cy+r],fill=col+(255,),outline='white',width=3)
        f=B(fs); w=max(d.textlength(l,font=f) for l in lines); lh=fs+5; h=lh*len(lines)
        bw,bh=w+8,h+6; dy=bh+4
        cands=[(cx+r+2,cy-bh/2),(cx-r-2-bw,cy-bh/2),(cx+r+2,cy-bh/2+dy),(cx+r+2,cy-bh/2-dy),(cx-r-2-bw,cy-bh/2+dy),(cx-r-2-bw,cy-bh/2-dy),(cx-bw/2,cy+r+4),(cx-bw/2,cy-r-4-bh),(cx+r+2,cy-bh/2+2*dy),(cx-r-2-bw,cy-bh/2-2*dy)]
        def ok(a,b): return 0<=a and a+bw<=c.width and 44<=b and b+bh<=c.height and all(a+bw<p[0] or a>p[2] or b+bh<p[1] or b>p[3] for p in PLACED)
        x0,y0=next(((a,b) for a,b in cands if ok(a,b)), cands[0])
        PLACED.append((x0-2,y0-2,x0+bw+2,y0+bh+2))
        d.rounded_rectangle([x0,y0,x0+w+8,y0+h+6],5,fill=(0,0,0,200))
        for i,l in enumerate(lines): d.text((x0+4,y0+3+i*lh),l,fill=(255,200,120) if g[i]['kind']=='table' else (170,210,255),font=f)
    d.rectangle([0,0,c.width,40],fill=(0,0,0,180)); d.text((12,8),title,fill='white',font=B(22))
    c.save(SP+name); return c.size
print(panel('map_overview.png',-60,1560,-1330,470,1500,'Setup: tables (orange) and A-frame signs (blue)',r=9,fs=13))
print(panel('map_north.png',0,880,60,395,1500,'North: Gates A and B, Lots A/B, warm-ups A and B'))
print(panel('map_east.png',760,1520,-300,395,1400,'East: Gate C, Lot C, Warm-up C, Gate D, Band Alley'))
print(panel('map_stadium.png',380,880,-600,-130,1300,'Stadium: admissions, concessions, water, trophy table'))
print(panel('map_gatee.png',1180,1500,-1320,-1150,1100,'Gate E and the overflow grass'))
# legend
L=[f"{t['id']}  {t['title']}" for t in T]
f=B(17); h=30*len(L)+60; lg=Image.new('RGB',(760,h),'white'); d=ImageDraw.Draw(lg)
d.text((14,12),'Key',fill='black',font=B(22))
for i,t in enumerate(T):
    y=50+i*30; d.ellipse([14,y+3,32,y+21],fill=COL[t['kind']]); d.text((42,y),f"{t['id']}  {t['title']}",fill='black',font=f)
lg.save(SP+'map_key.png'); print(lg.size)
