"""Miamisburg Lot A light-pole options (Oct 23): runs the plan variants and writes one compare page.
   Run from pkg/:  python3 ../tools/analysis/lot_a_lights_sims.py  -> out/_scratch/lot_a_lights_sims.html
   Event-specific analysis kept for reference; the chosen option became gen_plans.py LOTA_SPLIT='4'."""
import json, base64, subprocess, sys, os, io
sys.path.insert(0, os.getcwd())
ALL_PLANS=['south','south_hc','south_v2','south_v2hc','north_a','north_flip','north_flip_b','north_flip_b2','north_b']
ACTIVE=['north_flip_b','north_flip','north_a']   # V1 = north_flip_b (default)   # Oct 19: South options + North pull-through archived (Jarrett)
PLANS=ALL_PLANS if '--all' in sys.argv else ACTIVE
OUTHTML='out/archive/miamisburg_plans_compare_all.html' if '--all' in sys.argv else 'out/miamisburg_plans_compare.html'
LABEL={'south':'South Lot Plan','south_hc':'South + crew tweaks','south_v2':'South v2 (Row 2 narrowed)','south_v2hc':'South v2 + crew tweaks','north_a':'North Lot Plan (Exit Only drop)','north_flip':'North flipped (early trucks in Lot B)','north_flip_b':'V1.4: North flipped + pull-through drop','north_flip_b2':'V1 + late-day car entry via pull-through','north_b':'North Lot Plan (pull-through drop)'}

FILES={'now':'out/plan_north_flip_b_expected.json','opt1':'out/_scratch/plan_north_flip_b_lota1.json','opt2':'out/_scratch/plan_north_flip_b_lota2.json','opt3':'out/_scratch/plan_north_flip_b_lota3.json','opt4':'out/_scratch/plan_north_flip_b_lota4.json'}
LABEL={'now':'Now (Fairborn through the Lot A lights)','opt1':'Option 1: all 5 in Lot A, bays meet at A2','opt2':'Option 2: Lebanon to Lot B lane 2 (waits 14 min)','opt3':'Option 3: John Hardin to Lot B lane 5 (behind Taylor)','opt4':'Option 4: Fairborn + Lebanon stacked, short wide bays'}
PLANS=['opt4','now','opt1','opt2','opt3']; OUTHTML='out/_scratch/lot_a_lights_sims.html'
import score as _score
SC={p:_score.score(FILES[p]) for p in PLANS}

try:
    import cv2
    im=cv2.imread('base/MHS_campus_ortho_clean.jpg'); h,w=im.shape[:2]; sc=2400/w
    small=cv2.resize(im,(2400,int(h*sc)),interpolation=cv2.INTER_AREA); ok,buf=cv2.imencode('.jpg',small,[cv2.IMWRITE_JPEG_QUALITY,74]); raw=buf.tobytes(); W,H=small.shape[1],small.shape[0]
except ImportError:
    from PIL import Image; Image.MAX_IMAGE_PIXELS=None
    im=Image.open('base/MHS_campus_ortho_clean.jpg').convert('RGB'); w,h=im.size; sc=2400/w; small=im.resize((2400,int(h*sc)),Image.LANCZOS)
    b=io.BytesIO(); small.save(b,'JPEG',quality=74); raw=b.getvalue(); W,H=small.size
b64=base64.b64encode(raw).decode()
o=json.load(open('base/ortho.json')); cfg={'S':o['S']*sc,'X0':o['X0'],'Y0':o['Y0'],'W':W,'H':H}
ALL={'default':PLANS[0]}
for p in PLANS:
    D=json.load(open(FILES[p]))
    D['static'].setdefault('bays',[]).extend({'name':'light pole','style':'cone','pts':[(x-3,y-3),(x+3,y-3),(x+3,y+3),(x-3,y+3)]} for x,y in [(155,266),(220,274)])
    lab=D.get('lotlabel',{}); D['bandinfo']={}
    for e in D['entities']:
        if e['kind']!='band' or e['name'] not in lab: continue
        b=next((x for x in D['bands'] if x['name']==e['name']),{})
        D['bandinfo'][e['name']]={'lot':lab[e['name']],'wu':b.get('wu'),'lotpt':e['legs'][0]['pts'][-1]}
    s=SC[p]; D['score']={'enc':s['crossover']['car_band_encounters'],'enc_hc':s['crossover']['hc_encounters'],'trk':s['crossover']['cars_past_working_trucks'],
        'trk_hc':s['crossover']['hc_past_working_trucks'],'day':s['parking']['regular_day'],'eve':s['parking']['regular_evening'],'hc':s['parking']['handicap'],
        'ovf':s['parking']['overflow_cars'],'full':s['parking']['lot_full_at'],'inter':s['traffic']['car_truck_bus_interactions'],'holds':s['traffic']['early_truck_holds'],
        'drive':s['traffic']['control_points']['drive south of the sign']['cars_total']}
    D.pop('carlog',None)
    ALL[p]=D
tpl=open('template.html').read()
opts=''.join(f'<option value="{p}"{" selected" if p==PLANS[0] else ""}>{LABEL[p]}</option>' for p in PLANS)
rep=[("const DATA=__DATA__;","const ALL=__ALL__; let DATA=ALL[ALL.default];"),
 ("const K=DATA.static.kml; const BUSLOT=K['Bus Lot'],LANE=K['No Traffic Lane'],MAINLOT=K['Main Lot ( Truck B and Spectator'],LOTA=K['Truck Lot A'],LOTC=K['Lot C'],WUA=K['Warm up A'],WUB=K['Warm Up B'],WUC=K['Warm Up C'];",
  "let K,BUSLOT,LANE,MAINLOT,LOTA,LOTC,WUA,WUB,WUC,FIELD,PATHS; function loadScn(){K=DATA.static.kml;BUSLOT=K['Bus Lot'];LANE=K['No Traffic Lane'];MAINLOT=K['Main Lot ( Truck B and Spectator'];LOTA=K['Truck Lot A'];LOTC=K['Lot C'];WUA=K['Warm up A'];WUB=K['Warm Up B'];WUC=K['Warm Up C'];FIELD=K['Performance Field'];PATHS=DATA.static.paths||PATHS0;const c=document.getElementById('st_blc');if(c)c.textContent=DATA.static.buslot_cap||38;scoreBox();}"),
 ("const FIELD=K['Performance Field'];",""),
 ("const PATHS=[","const PATHS0=["),
 ('<label class="tg">speed',f'<label class="tg">plan <select id="scn">{opts}</select></label><label class="tg">speed'),
 ("Q('t').addEventListener(","Q('scn').onchange=e=>{DATA=ALL[e.target.value];loadScn();}; Q('t').addEventListener("),
 ("ctx.fillStyle='#ffffff18';ctx.fill();ctx.lineWidth=1.2*lw+0.8;ctx.strokeStyle='#ffffffb0';ctx.setLineDash([4*lw+2,3*lw+2]);ctx.stroke();ctx.setLineDash([]);",
  "const ST={truck:['#ffe08a30','#ffe08a',[]],spec:['#4a90ff1c','#9cc2ff',[6,4]],cone:['#ff8a3d45','#ff8a3d',[3,3]],bus:['#ffd00030','#ffd000',[]],arrow:['#ffffffd0','#ffffff',[]]};const sb=ST[b.style]||['#ffffff18','#ffffffb0',[4,3]];ctx.fillStyle=sb[0];ctx.fill();ctx.lineWidth=1.6*lw+1;ctx.strokeStyle=sb[1];ctx.setLineDash(sb[2].map(v=>v*lw+2));ctx.stroke();ctx.setLineDash([]);"),
 ("<b id=\"st_bl\">0</b>/38","<b id=\"st_bl\">0</b>/<span id=\"st_blc\">38</span>"),
 ('<span>Lane pickup: <b id="st_ln">0</b>/10</span><span>Lot B (spokes): <b id="st_sp">0</b></span>',
  '<span>Spectator cars parked: <b id="st_cp">0</b> · stalls open now: <b id="st_cc">0</b></span><span>moving: <b id="st_cm">0</b></span><span>sent to grass/street: <b id="st_co">0</b></span>'),
 ("Q('st_ln').textContent=st.ln;Q('st_sp').textContent=st.sp;",
  "Q('st_cp').textContent=st.cp;Q('st_cm').textContent=st.cm;const SS=DATA.static;const SC=SS.spec_caps,he=SC.hc_evening||0;Q('st_cc').textContent=(SC.regular+SC.hc-he+((SS.row1_opens&&t>=SS.row1_opens)?SC.evening_extra+he:0));Q('st_co').textContent=((DATA.grasslog||[]).concat(DATA.streetlog||[])).filter(g=>g[0]<=t).length;"),
 ("let st={tr:0,bu:0,bl:0,ln:0,sp:0,lot:0,wu:0,fd:0};","let st={tr:0,bu:0,bl:0,ln:0,sp:0,lot:0,wu:0,fd:0,cp:0,cm:0};const showC=Q('l_ca').checked;"),
 ("  } else if(e.kind==='props'){",
  "  } else if(e.kind==='car'){ if(p.moving)st.cm++; else st.cp++; if(!showC)continue; ctx.save();ctx.translate(fx(p.x),fy(p.y));ctx.rotate(-p.h);ctx.fillStyle=e.hc?'#33d6ff':(p.moving?'#ff4d4d':'#b58ad0');ctx.fillRect(-8*S,-3.4*S,16*S,6.8*S);if(p.moving){ctx.strokeStyle='#fff';ctx.lineWidth=lw+0.4;ctx.strokeRect(-8*S,-3.4*S,16*S,6.8*S);}ctx.restore();\n  } else if(e.kind==='props'){"),
 ('<label class="tg"><input type="checkbox" id="l_ba" checked>bands</label>','<label class="tg"><input type="checkbox" id="l_ca" checked>cars</label><label class="tg"><input type="checkbox" id="l_ba" checked>bands</label>'),
 ('<span class="sw" style="background:#ffc800"></span>bus</div>','<span class="sw" style="background:#ffc800"></span>bus</div><div style="margin-top:4px"><span class="sw" style="background:#ff4d4d"></span>spectator car moving <span class="sw" style="background:#b58ad0"></span>parked <span class="sw" style="background:#33d6ff"></span>handicap</div>'),
 ('<details><summary>Band status</summary>','<div id="score" style="font-size:12px;margin-top:4px;border-top:1px solid #8884;padding-top:4px"></div><details><summary>Band status</summary>'),
 ("rows.push([e.name,e.cls,loc==='walk'?(p.moving?'walking':'—'):loc==='lot'?'at trucks':loc==='wu'?'warm-up':'field / stands']);","rows.push(bandRow(e,p,loc));"),
 ("Q('bands').innerHTML=rows.map(r=>`<div><span>${r[0]} <span style=\"color:var(--muted)\">${r[1]}</span></span><span>${r[2]}</span></div>`)",
  "Q('bands').innerHTML=rows.map(r=>`<div><span style=\"flex:1\">${r[0]} <span style=\"color:var(--muted)\">${r[1]}</span></span><span>${r[2]}</span><span style=\"color:var(--muted);min-width:10.5em;text-align:right\">${r[3]}</span></div>`)"),
 ("max-width:min(380px,92vw)","max-width:min(480px,94vw)"),
 ("<title>Miamisburg Invitational — Site Flow Animation (Oct 24, 2026)</title>","<title>Lot A Lights: Options</title>")]
rep.append(("for(const b of (DATA.static.bays||[])){const p=b.pts;","for(const b of (DATA.static.bays||[])){if((b.t0!=null&&t<b.t0)||(b.t1!=null&&t>=b.t1))continue;const p=b.pts;"))   # timed bays: truck bays vanish when their trucks leave, cone lines move
for a,b in rep:
    assert a in tpl, a[:60]; tpl=tpl.replace(a,b)
BANDROW="""function bandRow(e,p,loc){const bi=(DATA.bandinfo||{})[e.name]||{};const d=(a,b)=>Math.hypot(a[0]-b[0],a[1]-b[1]);const here=[p.x,p.y];let st;
 const VS=K['Visitor Stands'];const wuOf=q=>inPoly(WUA,q[0],q[1])?'A':inPoly(WUB,q[0],q[1])?'B':inPoly(WUC,q[0],q[1])?'C':null;
 const stage=q=>q[1]<-330&&q[1]>-420&&q[0]>570&&q[0]<790;
 if(p.moving){const q=p.leg.pts[p.leg.pts.length-1];const w=wuOf(q);
  st=bi.lotpt&&d(q,bi.lotpt)<40?'→ trucks':w?('→ warm-up '+w):q[1]<-1150?'→ buses':(FIELD&&inPoly(FIELD,q[0],q[1]))?'→ field':stage(q)?'→ staging':((VS&&inPoly(VS,q[0],q[1]))||d(q,[805,-540])<30)?'→ stands':'walking';}
 else{const w=wuOf(here);st=bi.lotpt&&d(here,bi.lotpt)<40?'at trucks':w?('warm-up '+w):(FIELD&&inPoly(FIELD,p.x,p.y))?'performing':d(here,[805,-540])<40?'in stands':p.y<-1150?'at buses':stage(here)?'staging':'—';}
 return [e.name,e.cls,st,(bi.lot||'')+(bi.wu?' · WU '+bi.wu:'')];}
function scoreBox(){const s=DATA.score,b=document.getElementById('score');if(!s||!b)return;
 b.innerHTML=`<b>Whole-day score (expected crowd)</b><br>Student ↔ moving-car encounters: <b>${s.enc}</b> (${s.enc_hc} handicap) · cars passing working trucks: <b>${s.trk}</b> (${s.trk_hc} HC)<br>`+
 `Cars on the drive south of the sign: <b>${s.drive}</b> · car–truck/bus close calls: <b>${s.inter}</b> · early-truck holds: ${s.holds}<br>`+
 `Spectator stalls: <b>${s.day}</b> day / <b>${s.eve}</b> evening + ${s.hc} HC · lot full: <b>${s.full||'never'}</b> · overflow: <b>${s.ovf}</b> cars`;}"""
i=tpl.index('const ZONES='); j=tpl.index(';',tpl.index(']',i))+1; tpl=tpl[:j]+' '+BANDROW+' loadScn(); '+tpl[j:]
html=tpl.replace('__CFG__',json.dumps(cfg)).replace('__ALL__',json.dumps(ALL,separators=(',',':'))).replace('__IMG__',b64)
os.makedirs(os.path.dirname(OUTHTML),exist_ok=True); open(OUTHTML,'w').write(html); print('wrote',OUTHTML,round(len(html)/1e6,2),'MB')
