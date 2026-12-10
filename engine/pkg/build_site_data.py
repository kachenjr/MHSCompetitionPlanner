"""Export the event's chosen plan for its website (paths: ev.py).
usage: EVENT=<id> python build_site_data.py        (or the current event)
reads   events/<id>/out/plan_<PLAN>_expected.json   (PLAN = event.json pipeline.plan)
writes  events/<id>/app/site.json            bands, schedule, bays, truck/bus routes, map layers (no spectator cars)
        school/public/map/ortho.jpg          the aerial, 2400 px wide (the same for every event)
        events/<id>/public/sim/<page>.html   the animation (this plan only, cars off by default; ?t=<min after 10:00>&cars=0&cx=&cy=&z=);
                                             sources from event.json pipeline.sim [[out file, page], ...]"""
import json, math, sys, os, io
import ev
from PIL import Image
Image.MAX_IMAGE_PIXELS=None
PLAN=ev.PLAN   # AA: 'aa' (gen_aa.py + build_aa_sim.py first)
D=json.load(open(ev.plan_file())); S=D['static']; K=S['kml']
os.makedirs(f'{ev.SCHOOL_PUBLIC}/map',exist_ok=True); os.makedirs(f'{ev.PUBLIC}/sim',exist_ok=True)
# ---- map image + transform (same as the animation page)
im=Image.open(ev.AERIAL).convert('RGB'); w,h=im.size; sc=2400/w
small=im.resize((2400,int(h*sc)),Image.LANCZOS); small.save(f'{ev.SCHOOL_PUBLIC}/map/ortho.jpg','JPEG',quality=76,optimize=True)
o=json.load(open(f'{ev.BASE}/ortho.json')); MAP={'S':o['S']*sc,'X0':o['X0'],'Y0':o['Y0'],'W':small.size[0],'H':small.size[1],'img':'map/ortho.jpg'}
lat0=39.6276; lon0=-84.2608; mx=111320*math.cos(math.radians(lat0))*3.28084; my=110574*3.28084
GEO={'lat0':lat0,'lon0':lon0,'ftPerDegLon':mx,'ftPerDegLat':my}   # x_ft=(lon-lon0)*ftPerDegLon, y_ft=(lat-lat0)*ftPerDegLat
R=lambda p:[round(p[0],1),round(p[1],1)]
def pl(name): return [R(p) for p in K[name]] if name in K else None
LAYERS={
 'warmups':{'A':pl('Warm Up A'),'B':pl('Warm Up B'),'C':pl('Warm Up C')},
 'field':pl('Performance Field'),'stands':{'home':pl('Home Stands'),'visitor':pl('Visitor Stands')},
 'staging':[pl('Prop Staging Area 1')],'spectatorEntrance':pl('Spectator Entrance'),'busLot':pl('Bus Lot'),
 'gates':{k.split(' - ')[0]:pl(k) for k in K if k.startswith('Gate ') and ' - Student' not in k},
 'paths':{k:pl(k) for k in ['Bus and Truck ONLY entrance path - no specators','All Day Entrance to Parking','Late Show Optional Entrance to Parking',
     'Coned Path for Late Entry to Spectator Parking','Band Exit Option 1, narrow 65" gate','Band Exit Option 2, Same as Entrance','Main Band Entrance to Staging',
     'Prop Staging Path for Next Band','Less Steep Entrance for Frontline or Smaller Props','Lot C Bus Drop Off Path','Main Sidewalk Around School'] if k in K},
 'monitor':S.get('posts',[]),
 # Oct 20 KML (North 5): points of interest. Dumpsters = the fenced box south of the Lakota West bus line (traced from the aerial).
 'poi':{'directorAB':pl('Lot A/B Director Check In'),'directorC':pl('Lot C Director Check In'),'volunteer':pl('Volunteer Check In'),
        'hospitality':pl('Hospitality Entrance'),'restrooms':pl('Restrooms and Hospitality'),'flagPole':pl('Flag Pole'),'picnic':pl('Picnic area'),
        'dumpsters':[[987,-169],[1053,-169],[1053,-195],[987,-195],[987,-169]]},
 'indoor':{k:pl(k) for k in ['Path to Hosptality/Restrooms (Commons)','Path to Critique','Path to Restrooms A/B','Path to Hospitality ( Commons ) A/B side'] if k in K},
}
BAYS=S['bays']; PB={x['id']:x for x in S.get('parkBays',[])}
ents=D['entities']
def heading(p):
    a,b=p[-2],p[-1]; return round(math.degrees(math.atan2(b[1]-a[1],b[0]-a[0])),1)
VL={'semi':(72,8.5),'box':(26,8),'trailer':(44,7),'cbus':(40,8.5),'car':(16,6.5)}
def first_gate(route):
    """gate nearest the point where a route first enters campus (same rule as school_maps.py)"""
    inside=lambda q:q[1]<345 and q[0]<1480 and q[0]>-60
    G=LAYERS['gates']
    for i in range(len(route)-1):
        for k in range(41):
            q=(route[i][0]+(route[i+1][0]-route[i][0])*k/40,route[i][1]+(route[i+1][1]-route[i][1])*k/40)
            if inside(q): return min(G,key=lambda g:math.hypot(q[0]-sum(p[0] for p in G[g])/2,q[1]-sum(p[1] for p in G[g])/2))
    return None
bands=[]
for b in D['bands']:
    nm=b['name']; be=next(e for e in ents if e['kind']=='band' and e['name']==nm)
    trucks=[]
    for e in ents:
        if e['kind']=='truck' and e.get('band')==nm:
            lin=e['legs'][0]; lout=e['legs'][-1]
            trucks.append({'id':e['name'],'kind':e['vkind'],'len':VL[e['vkind']][0],'wid':VL[e['vkind']][1],'park':R(lin['pts'][-1])+[heading(lin['pts'])],
                           'routeIn':[R(p) for p in lin['pts']],'routeOut':[R(p) for p in lout['pts']],'tIn':lin['t0'],'tPark':lin['t1'],'tOut':lout['t0']})
    buses=[]
    for e in ents:
        if e['kind']=='bus' and e.get('band')==nm:
            L=e['legs']; drop=L[0]
            toLot=L[1] if len(L)>1 else None
            if PLAN=='aa': park=toLot['pts'][-1]   # AA buses: drop, to their bus lot bay, out
            else: park=L[2]['pts'][-1] if len(L)>2 else (toLot['pts'][-1] if toLot else drop['pts'][-1])
            buses.append({'id':e['name'],'drop':R(drop['pts'][-1]),'routeDrop':[R(p) for p in drop['pts']],'routeLot':[R(p) for p in toLot['pts']] if toLot else [],
                          'park':R(park),'tDrop':drop['t1'],'tLot':(toLot['t1'] if PLAN=='aa' else L[2]['t1'] if len(L)>2 else None)})
    lab=D['lotlabel'].get(nm,'')
    if PLAN=='aa': bay=[PB[i] for i in b['bays']]   # AA: the school's parking bays (A1, C8, ...: Nov 2)
    else: bay=[x for x in BAYS if x['style']=='truck' and (x['name'].replace(' (evening)','')==nm or x['name'].endswith(' '+nm) or (nm=='Lakota West' and x['name'].startswith('Lakota')))]
    legs=be['legs']; tl=be['timeline']
    def leg_at(key):
        t=next((x['t'] for x in tl if x['key']==key),None)
        if t is None: return None
        g=min(legs,key=lambda g:abs(g['t0']-t)); return [R(p) for p in g['pts']]
    lotpt=R(legs[0]['pts'][-1])
    T={x['key']:x['t'] for x in tl}
    def legs_from(key, until=None):   # all band legs starting at/after a timeline step (and before the next one, if given)
        t0=T.get(key); t1=T.get(until) if until else 1e9
        if t0 is None: return []
        return [[R(p) for p in g['pts']] for g in legs if t0-0.6<=g['t0']<t1-0.6]
    pe=next((e for e in ents if e['kind']=='props' and e.get('band')==nm),None)
    props={'in':[R(p) for p in pe['legs'][0]['pts']],'stage':[R(p) for g in pe['legs'][1:-1] for p in g['pts']],'out':[R(p) for p in pe['legs'][-1]['pts']]} if pe else None
    bands.append({'name':nm,'cls':b['cls'],'students':be.get('students'),'checkin':b['checkin'],'wu':b['wu'],'wustart':b['wustart'],'perform':b['perform'],
                  'lotLabel':lab,'bays':b.get('bays',[]),'area':b['area'],'lotpt':lotpt,'bay':[x['pts'] for x in bay],'trucks':sorted(trucks,key=lambda t:t['tIn']),'buses':sorted(buses,key=lambda x:x['tDrop']),
                  'timeline':tl,'walkIn':[R(p) for p in legs[0]['pts']],'walkToWU':leg_at('leave_for_wu'),'walkToField':leg_at('leave_for_field'),
                  'onField':leg_at('perform'),'walkBack':leg_at('back_to_trucks'),'walkToStands':leg_at('to_stands'),'walkAfterAwards':legs_from('to_buses'),
                  'props':props,'host':bool(b.get('host')),'directorCheckin':('AB' if b['area'] in('A','A2','B') else 'C' if b['area'] in('C','L') else None),'gateIn':first_gate(trucks[0]['routeIn']) if trucks else None,'gateOut':first_gate(trucks[0]['routeOut'][::-1]) if trucks else None})
import re as _re
for b in bands:   # which bands have a field logo (site/public/logos/<slug>.png, from band_logos.py)
    lg=_re.sub(r'[^a-z0-9]+','_',b['name'].lower()).strip('_'); b['logo']=lg if os.path.exists(f'{ev.PUBLIC}/logos/{lg}.png') else None
bands.sort(key=lambda x:x['checkin'])
spec={'regularDay':S['spec_caps']['regular'],'regularEvening':S['spec_caps']['regular']+S['spec_caps']['evening_extra'],'handicap':S['spec_caps']['hc'],
      'lateOpens':S.get('row1_opens'),'awards':S['awards']}
EVT=S.get('event',{})
OUT={'title':EVT.get('title',ev.CFG['name']),'date':EVT.get('date',ev.CFG['day']),'tz':'America/New_York','t0':'10:00','plan':S['scenario'],'version':ev.PIPELINE.get('version','AA' if PLAN=='aa' else PLAN),
     'map':MAP,'geo':GEO,'layers':LAYERS,'bays':BAYS,'parkBays':S.get('parkBays',[]),'bands':bands,'spectators':spec}
json.dump(OUT,open(f'{ev.APP}/site.json','w'),separators=(',',':'))
print('site.json', round(os.path.getsize(f'{ev.APP}/site.json')/1e3),'kB,',len(bands),'bands')
# ---- simulation page: this plan only, image as a file, URL params
def write_sim(src, dst):
    tpl=open(src).read()
    start=tpl.index('const ALL=')+len('const ALL='); end=tpl.index('; let DATA=ALL[ALL.default];')
    ALL=json.loads(tpl[start:end]); ONE={'default':PLAN,PLAN:ALL[PLAN]}
    html=tpl[:start]+json.dumps(ONE,separators=(',',':'))+tpl[end:]
    i=html.index('const IMG="data:image/jpeg;base64,'); j=html.index('"',i+len('const IMG="'))
    html=html[:i]+'const IMG="../map/ortho.jpg'+html[j:]
    html=html.replace('<title>Parking Plans Compared</title>','<title>Site Flow Simulation</title>')
    PARAMS="""<script>(function(){try{const q=new URLSearchParams(location.search);
     const tt=q.get('t'); if(tt!==null){t=Math.max(typeof TMIN!=='undefined'?TMIN:0,Math.min(typeof TMAX!=='undefined'?TMAX:750,+tt));}
     if(q.get('cars')!=='1'){const c=document.getElementById('l_ca'); if(c){c.checked=false; c.parentElement.style.display='none';}
       const sc=document.getElementById('score'); if(sc) sc.style.display='none';
       for(const id of ['st_cp','st_cm','st_co']){const e=document.getElementById(id); if(e&&e.parentElement) e.parentElement.style.display='none';}
       document.querySelectorAll('#legend > div').forEach(d=>{if(/spectator car/.test(d.textContent||'')) d.style.display='none';});}
     const sel=document.getElementById('scn'); if(sel&&sel.parentElement) sel.parentElement.style.display='none';
     const cx=q.get('cx'),cy=q.get('cy'); if(cx!==null&&cy!==null){const z=+(q.get('z')||2.2); const go=()=>{fit(); view.s*=z; const r=cv.getBoundingClientRect(); view.x=-fx(+cx)*view.s+r.width*devicePixelRatio/2; view.y=-fy(+cy)*view.s+r.height*devicePixelRatio/2;}; if(img.complete) go(); else img.addEventListener('load',go); setTimeout(go,300);}
     if(q.get('play')==='1') setTimeout(()=>document.getElementById('play').click(),400);
     const mk=q.get('mark'); if(mk){window.MARKS=mk.split(';').map(x=>{const p=x.split(',');return [+p[0],+p[1],decodeURIComponent(p.slice(2).join(','))];}).filter(m=>!isNaN(m[0]));}
     if(q.get('embed')==='1'){   // compact view inside a volunteer page: just the map, play, time and speed
       for(const id of ['stats','legend','rst','cpy']){const e=document.getElementById(id); if(e) e.style.display='none';}
       document.querySelectorAll('#ctl label.tg').forEach(l=>{if(!l.querySelector('#spd')) l.style.display='none';});
       const c=document.getElementById('ctl'); if(c){c.style.padding='6px 8px';c.style.gap='6px 10px';}}
    }catch(e){console.error(e)}})();</script></body>"""
    # Legend folds away (closed by default on phones, where it covers the map)
    LEGEND="""<style>#legtog{display:flex;width:100%;justify-content:space-between;align-items:center;gap:8px;background:none;color:inherit;border:0;padding:0;font:600 12px/1.4 inherit;cursor:pointer}
    #legtog::after{content:"\\25BE";font-size:13px}#legend.folded #legtog::after{content:"\\25B8"}#legend.folded>div{display:none}#legend:not(.folded) #legtog{margin-bottom:4px}</style>
    <script>(function(){const L=document.getElementById('legend');if(!L)return;const b=document.createElement('button');b.id='legtog';b.type='button';b.textContent='Legend';
     b.setAttribute('aria-expanded','true');L.prepend(b);const set=f=>{L.classList.toggle('folded',f);b.setAttribute('aria-expanded',String(!f));};
     set(matchMedia('(max-width: 700px)').matches);b.addEventListener('click',()=>set(!L.classList.contains('folded')));})();</script>"""
    # Site status box folds away too (folded by default on phones, where it covers the map); folded, it still shows trucks and buses on site
    STATS="""<style>#sttog{display:flex;width:100%;justify-content:space-between;align-items:center;gap:8px;background:none;color:inherit;border:0;padding:0;font:600 12px/1.4 inherit;cursor:pointer}
    #sttog::after{content:"\\25BE";font-size:13px}#stats.folded #sttog::after{content:"\\25B8"}#stats.folded>*:not(#sttog){display:none}#stats:not(.folded) #sttog{margin-bottom:4px}#sttog small{font-weight:400;opacity:.8}</style>
    <script>(function(){const S=document.getElementById('stats');if(!S)return;const b=document.createElement('button');b.id='sttog';b.type='button';b.innerHTML='Site status <small></small>';
     b.setAttribute('aria-expanded','true');S.prepend(b);const sm=b.querySelector('small');const set=f=>{S.classList.toggle('folded',f);b.setAttribute('aria-expanded',String(!f));};
     const tick=()=>{const t=document.getElementById('st_tr'),u=document.getElementById('st_bu');sm.textContent=S.classList.contains('folded')&&t&&u?`trucks ${t.textContent} \u00b7 buses ${u.textContent}`:'';};
     set(matchMedia('(max-width: 700px)').matches);tick();setInterval(tick,1000);b.addEventListener('click',()=>{set(!S.classList.contains('folded'));tick();});})();</script>"""
    COPY='<div id="cpy" style="position:fixed;right:8px;bottom:4px;font:10px/1.2 sans-serif;color:#fff;opacity:.55;pointer-events:none;z-index:5">© 2026 Short Guy Studios</div>'   # Jarrett, Oct 29: small copyright on every page
    assert html.count('</body>')==1; html=html.replace('</body>',COPY+LEGEND+STATS+PARAMS)
    open(f'{ev.PUBLIC}/sim/{dst}','w').write(html); print('sim page',dst,round(len(html)/1e6,2),'MB')
# AA: the public page ends at the peak (prelims awards); the crew site links the whole day (sim/full.html)
for src, dst in ev.PIPELINE.get('sim', [[f'plan_{PLAN}_compare.html', 'index.html']]): write_sim(os.path.join(ev.OUT, src), dst)
