"""Build one page with both scenarios: python build_compare.py -> out/miamisburg_site_flow_compare.html
Runs gen.py (North Lot Plan) and gen_south.py (South Lot Plan), audits both with audit2.py, injects both into template.html."""
import json, base64, subprocess, sys, cv2
import os
for g in ('gen.py','gen_south.py'): subprocess.run([sys.executable,g],check=True)
subprocess.run([sys.executable,'gen_south.py'],check=True,env=dict(os.environ,EARLY_DELAY='15',OUT='out/anim_south_delay15.json'))   # what-if: early trucks 15 min late
for f in ('out/anim.json','out/anim_south.json','out/anim_south_delay15.json'): subprocess.run([sys.executable,'audit2.py',f,'--quiet'])
im=cv2.imread('base/MHS_campus_ortho_clean.jpg'); h,w=im.shape[:2]; sc=2400/w
small=cv2.resize(im,(2400,int(h*sc)),interpolation=cv2.INTER_AREA)
ok,buf=cv2.imencode('.jpg',small,[cv2.IMWRITE_JPEG_QUALITY,74]); b64=base64.b64encode(buf.tobytes()).decode()
o=json.load(open('base/ortho.json')); cfg={'S':o['S']*sc,'X0':o['X0'],'Y0':o['Y0'],'W':small.shape[1],'H':small.shape[0]}
ALL={'default':'south','south':json.load(open('out/anim_south.json')),'north':json.load(open('out/anim.json')),'south530':json.load(open('out/anim_south_delay15.json'))}
# band-status panel: where each band's trucks are and which warm-up it uses (lotpt = end of the band's first walk = its truck bay)
for key,D in ALL.items():
    if key=='default': continue
    lab=D.get('lotlabel',{}); D['bandinfo']={}
    for e in D['entities']:
        if e['kind']!='band': continue
        b=next((x for x in D['bands'] if x['name']==e['name']),None)
        if not b: continue
        lot=lab.get(e['name']) or {'A':'Lot A ','B':'Lot B ','C':'Lot C ','L':'Lane '}.get(b.get('lot'),'')+str(b.get('bay',''))
        D['bandinfo'][e['name']]={'lot':lot,'wu':b.get('wu'),'lotpt':e['legs'][0]['pts'][-1]}
tpl=open('template.html').read()
rep=[("const DATA=__DATA__;","const ALL=__ALL__; let DATA=ALL[ALL.default];"),
 ("const K=DATA.static.kml; const BUSLOT=K['Bus Lot'],LANE=K['No Traffic Lane'],MAINLOT=K['Main Lot ( Truck B and Spectator'],LOTA=K['Truck Lot A'],LOTC=K['Lot C'],WUA=K['Warm up A'],WUB=K['Warm Up B'],WUC=K['Warm Up C'];",
  "let K,BUSLOT,LANE,MAINLOT,LOTA,LOTC,WUA,WUB,WUC,FIELD,PATHS; function loadScn(){K=DATA.static.kml;BUSLOT=K['Bus Lot'];LANE=K['No Traffic Lane'];MAINLOT=K['Main Lot ( Truck B and Spectator'];LOTA=K['Truck Lot A'];LOTC=K['Lot C'];WUA=K['Warm up A'];WUB=K['Warm Up B'];WUC=K['Warm Up C'];FIELD=K['Performance Field'];PATHS=DATA.static.paths||PATHS0;}"),
 ("const FIELD=K['Performance Field'];",""),
 ("const PATHS=[","const PATHS0=["),
 ('<label class="tg">speed','<label class="tg">plan <select id="scn"><option value="south" selected>South Lot Plan</option><option value="south530">South, trucks out 5:30</option><option value="north">North Lot Plan</option></select></label><label class="tg">speed'),
 ("Q('t').addEventListener(","Q('scn').onchange=e=>{DATA=ALL[e.target.value];loadScn();}; Q('t').addEventListener("),
  ("ctx.fillStyle='#ffffff18';ctx.fill();ctx.lineWidth=1.2*lw+0.8;ctx.strokeStyle='#ffffffb0';ctx.setLineDash([4*lw+2,3*lw+2]);ctx.stroke();ctx.setLineDash([]);",
  "const ST={truck:['#ffe08a30','#ffe08a',[]],spec:['#4a90ff1c','#9cc2ff',[6,4]],cone:['#ff8a3d45','#ff8a3d',[3,3]],bus:['#ffd00030','#ffd000',[]]};const sb=ST[b.style]||['#ffffff18','#ffffffb0',[4,3]];ctx.fillStyle=sb[0];ctx.fill();ctx.lineWidth=1.6*lw+1;ctx.strokeStyle=sb[1];ctx.setLineDash(sb[2].map(v=>v*lw+2));ctx.stroke();ctx.setLineDash([]);"),
  ("<b id=\"st_bl\">0</b>/38","<b id=\"st_bl\">0</b>/<span id=\"st_blc\">38</span>"),
 ("FIELD=K['Performance Field'];PATHS=DATA.static.paths||PATHS0;}","FIELD=K['Performance Field'];PATHS=DATA.static.paths||PATHS0;const c=document.getElementById('st_blc');if(c)c.textContent=DATA.static.buslot_cap||38;}"),
 ("rows.push([e.name,e.cls,loc==='walk'?(p.moving?'walking':'—'):loc==='lot'?'at trucks':loc==='wu'?'warm-up':'field / stands']);","rows.push(bandRow(e,p,loc));"),
 ("Q('bands').innerHTML=rows.map(r=>`<div><span>${r[0]} <span style=\"color:var(--muted)\">${r[1]}</span></span><span>${r[2]}</span></div>`)",
  "Q('bands').innerHTML=rows.map(r=>`<div><span style=\"flex:1\">${r[0]} <span style=\"color:var(--muted)\">${r[1]}</span></span><span>${r[2]}</span><span style=\"color:var(--muted);min-width:10.5em;text-align:right\">${r[3]}</span></div>`)"),
 ("max-width:min(380px,92vw)","max-width:min(480px,94vw)"),
 ("<title>Miamisburg Invitational — Site Flow Animation (Oct 24, 2026)</title>","<title>Site Flow Comparison</title>")]
for a,b in rep:
    assert a in tpl, a[:50]; tpl=tpl.replace(a,b)
BANDROW="""function bandRow(e,p,loc){const bi=(DATA.bandinfo||{})[e.name]||{};const d=(a,b)=>Math.hypot(a[0]-b[0],a[1]-b[1]);const here=[p.x,p.y];let st;
 const VS=K['Visitor Stands'];const wuOf=q=>inPoly(WUA,q[0],q[1])?'A':inPoly(WUB,q[0],q[1])?'B':inPoly(WUC,q[0],q[1])?'C':null;
 const stage=q=>q[1]<-330&&q[1]>-420&&q[0]>570&&q[0]<790;
 if(p.moving){const q=p.leg.pts[p.leg.pts.length-1];const w=wuOf(q);
  st=bi.lotpt&&d(q,bi.lotpt)<40?'→ trucks':w?('→ warm-up '+w):q[1]<-1150?'→ buses':(FIELD&&inPoly(FIELD,q[0],q[1]))?'→ field':stage(q)?'→ staging':((VS&&inPoly(VS,q[0],q[1]))||d(q,[805,-540])<30)?'→ stands':'walking';}
 else{const w=wuOf(here);st=bi.lotpt&&d(here,bi.lotpt)<40?'at trucks':w?('warm-up '+w):(FIELD&&inPoly(FIELD,p.x,p.y))?'performing':d(here,[805,-540])<40?'in stands':p.y<-1150?'at buses':stage(here)?'staging':'—';}
 return [e.name,e.cls,st,(bi.lot||'')+(bi.wu?' · WU '+bi.wu:'')];}"""
i=tpl.index('const ZONES='); j=tpl.index(';',tpl.index(']',i))+1; tpl=tpl[:j]+' loadScn(); '+BANDROW+tpl[j:]
html=tpl.replace('__CFG__',json.dumps(cfg)).replace('__ALL__',json.dumps(ALL)).replace('__IMG__',b64)
open('out/miamisburg_site_flow_compare.html','w').write(html); print('wrote out/miamisburg_site_flow_compare.html',round(len(html)/1e6,2),'MB')
