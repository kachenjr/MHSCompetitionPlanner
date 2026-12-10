import json,math
from PIL import Image,ImageDraw,ImageFont
Image.MAX_IMAGE_PIXELS=None
F=json.load(open('newkml.json'))
im=Image.open('MHS_campus_ortho_clean.jpg').convert('RGB')
X0,Y0,S=-100,420,3; XA,XB,YA,YB=20,1360,-760,400; K=1.25
crop=im.crop((int((XA-X0)*S),int((Y0-YB)*S),int((XB-X0)*S),int((Y0-YA)*S))).resize((int((XB-XA)*K),int((YB-YA)*K)),Image.LANCZOS)
crop=Image.blend(crop,Image.new('RGB',crop.size,(25,25,25)),0.35).convert('RGBA')
ov=Image.new('RGBA',crop.size,(0,0,0,0)); d=ImageDraw.Draw(ov)
P=lambda x,y:((x-XA)*K,(YB-y)*K)
f=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSansCondensed-Bold.ttf',13)
COL={'Paths':(80,255,140),'Gates':(255,70,70),'Performance Areas':(80,200,255),'':(255,70,70),'Parking Areas - North Lot Plan':(200,120,255),'Lot Lines':(255,215,60),'Lot C':(255,150,40)}
short={'Main Sidewalk Around School':'Main sidewalk around school','Band Exit Option 1, narrow 65" gate':'Exit option 1 (65" gate)','Band Exit Option 2, Same as Entrance':'Exit option 2',
 'Less Steep Entrance for Frontline or Smaller Props':'Less-steep front-line entrance','Warm Up A and B to Sidewalk and around to performance entrance':'WU A/B → sidewalk'}
labels=[]
for n,v in F.items():
    c=COL.get(v['folder'],(255,255,255)); pts=[P(*p) for p in v['pts']]
    if v['geom']=='Polygon': d.polygon(pts,fill=c+(45,),outline=c+(255,),width=2)
    else: d.line(pts,fill=c+(255,),width=3 if v['folder']!='Lot Lines' else 4)
    lab=short.get(n,n.split(' - North')[0].replace('Lot B - ','').replace('Lot A ','A ').replace('Lot B ','B '))
    if v['folder']=='Lot Lines':
        import re; m=re.match(r'(.*?Lane \d+)',n); lab=(('A ' if n.startswith('Lot A') else 'B ')+re.search(r'Lane \d+',n).group(0)+': '+n.split('- ')[-1].replace(' Spots','').replace('Double ','').replace('Single ',''))
    mid=v['pts'][len(v['pts'])//2] if v['geom']!='Polygon' else (sum(p[0] for p in v['pts'])/len(v['pts']),sum(p[1] for p in v['pts'])/len(v['pts']))
    if v['folder']=='Lot Lines': mid=v['pts'][0]
    labels.append((P(*mid),lab,c))
for (X,Y),lab,c in labels:
    bb=d.textbbox((X+4,Y),lab,font=f,anchor='lm'); d.rectangle((bb[0]-2,bb[1]-1,bb[2]+2,bb[3]+1),fill=(0,0,0,190)); d.text((X+4,Y),lab,font=f,fill=c+(255,),anchor='lm')
out=Image.alpha_composite(crop,ov); D=ImageDraw.Draw(out)
D.rectangle((0,0,out.size[0],34),fill=(10,10,10,235)); D.text((10,8),'Your new KML, converted to the model frame (colors by folder: paths green, lot lines yellow, performance areas blue, gates red, North Lot Plan purple)',font=f,fill=(255,255,255))
out.convert('RGB').save('/mnt/user-data/outputs/new_kml_check.png',optimize=True); print(out.size)
