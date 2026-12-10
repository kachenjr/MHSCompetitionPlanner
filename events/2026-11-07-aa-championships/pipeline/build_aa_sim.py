"""AA Championships simulation page from the repo's player (template.html: same colors and pathing as Oct 24).
   python3 build_aa_sim.py  ->  out/aa_sim.html (the whole day, for the crew site) and out/aa_sim_public.html (the public
   site: ends at the peak, prelims awards, before anyone leaves; Jarrett, Nov 2). gen_aa.py first; then PLAN=aa build_site_data.py.
Only what AA needs changes: the time range comes from the data (the AA day starts before 10:00), the clock handles times
before 10:00, converted buses and parent cars get a shape, the title. © 2026 Short Guy Studios."""
import base64, io, json, os
from PIL import Image
HERE = os.path.dirname(os.path.abspath(__file__)); os.chdir(HERE)
Image.MAX_IMAGE_PIXELS = None
D = json.load(open('out/plan_aa_expected.json')); E = D['static']['event']; T0, T1 = E['t_min'], E['t_max']
D['bandinfo'] = {e['name']: {'lot': D['lotlabel'][e['name']], 'wu': next(b['wu'] for b in D['bands'] if b['name'] == e['name']), 'lotpt': e['legs'][0]['pts'][-1]}
                 for e in D['entities'] if e['kind'] == 'band'}
im = Image.open('base/MHS_campus_ortho_clean.jpg').convert('RGB'); w, h = im.size; sc = 2400 / w; small = im.resize((2400, int(h * sc)), Image.LANCZOS)
b = io.BytesIO(); small.save(b, 'JPEG', quality=74); b64 = base64.b64encode(b.getvalue()).decode(); W, H = small.size
o = json.load(open('base/ortho.json')); cfg = {'S': o['S'] * sc, 'X0': o['X0'], 'Y0': o['Y0'], 'W': W, 'H': H}
tpl = open('template.html').read()
def hm(t): m = round(t); hh = 10 + m // 60; return f'{(hh + 11) % 12 + 1}:{m % 60:02d}'
rep = [("const DATA=__DATA__;", "const ALL=__ALL__; let DATA=ALL[ALL.default];"),
       ('<title>Miamisburg Invitational — Site Flow Animation (Oct 24, 2026)</title>', '<title>MSBA Class AA Championships — Site Flow (Nov 7, 2026)</title>'),
       ('<button class="sec" id="rst">10:00</button><span id="clock">10:00 AM</span>', f'<button class="sec" id="rst">{hm(T0)}</button><span id="clock">{hm(T0)} AM</span>'),
       ('<input type="range" id="t" min="0" max="750" step="0.25" value="0">', f'<input type="range" id="t" min="{T0}" max="{T1}" step="0.25" value="{T0}">'),
       ("let t=0,playing=false,last=0;", f"let t={T0},playing=false,last=0;const TMIN={T0},TMAX={T1};"),
       ("const h=Math.floor(t/60)+10,m=Math.floor(t%60);", "const h=Math.floor(t/60)+10,m=Math.floor(((t%60)+60)%60);"),
       ("t=Math.min(750,t+dt*(+Q('spd').value)/60);if(t>=750)playing=false;", "t=Math.min(TMAX,t+dt*(+Q('spd').value)/60);if(t>=TMAX)playing=false;"),
       ("Q('rst').onclick=()=>{t=0;};", "Q('rst').onclick=()=>{t=TMIN;};"),
       ("if(e.key==='ArrowRight')t=Math.min(750,t+5);if(e.key==='ArrowLeft')t=Math.max(0,t-5);", "if(e.key==='ArrowRight')t=Math.min(TMAX,t+5);if(e.key==='ArrowLeft')t=Math.max(TMIN,t-5);"),
       ("const VEH={semi:[72,8.5,'#3c3c3c'],box:[26,8,'#2878c8'],trailer:[44,7,'#5a5a5a'],bus:[40,10,'#ffc800']};",
        "const VEH={semi:[72,8.5,'#3c3c3c'],box:[26,8,'#2878c8'],trailer:[44,7,'#5a5a5a'],cbus:[40,8.5,'#7a4fb5'],car:[16,6.5,'#8fa3b8'],bus:[40,10,'#ffc800']};"),
       # timed bays (each band's parking shows while its trucks are there) and styled bays, as in build_plans.py
       ("for(const b of (DATA.static.bays||[])){const p=b.pts;", "for(const b of (DATA.static.bays||[])){if((b.t0!=null&&t<b.t0)||(b.t1!=null&&t>=b.t1))continue;const p=b.pts;"),
       ("ctx.fillStyle='#ffffff18';ctx.fill();ctx.lineWidth=1.2*lw+0.8;ctx.strokeStyle='#ffffffb0';ctx.setLineDash([4*lw+2,3*lw+2]);ctx.stroke();ctx.setLineDash([]);",
        "const ST={grid:['#ffffff06','#ffffff60',[2,2]],truck:['#ffe08a30','#ffe08a',[]],spec:['#4a90ff1c','#9cc2ff',[6,4]],cone:['#ff8a3d45','#ff8a3d',[3,3]],bus:['#ffd00030','#ffd000',[]]};const sb=ST[b.style]||['#ffffff18','#ffffffb0',[4,3]];"
        "ctx.fillStyle=sb[0];ctx.fill();ctx.lineWidth=1.2*lw+0.8;ctx.strokeStyle=sb[1];ctx.setLineDash(sb[2].map(x=>x*lw+2));ctx.stroke();ctx.setLineDash([]);"),
       # bay names (A1, C8, ...) in the middle of each bay, always on; school names only on the first of its bays
       ("if(Q('l_lb').checked){ctx.font=`${Math.max(9,11*lw+2)}px system-ui`;",
        "if(b.style==='grid'){const cx=p.reduce((s,q)=>s+q[0],0)/p.length,cy=p.reduce((s,q)=>s+q[1],0)/p.length;ctx.font=`600 ${Math.max(8,9*lw+2)}px system-ui`;ctx.textAlign='center';ctx.textBaseline='middle';ctx.fillStyle='#ffffffb0';ctx.fillText(b.name,fx(cx),fy(cy));ctx.textAlign='start';ctx.textBaseline='alphabetic';continue;}"
        "if(b.name&&Q('l_lb').checked){ctx.font=`${Math.max(9,11*lw+2)}px system-ui`;")]
for a, c in rep:
    assert a in tpl, a[:70]; tpl = tpl.replace(a, c)
def write(D, t1, fn):
    page = tpl.replace(f'max="{T1}"', f'max="{t1}"').replace(f'TMAX={T1}', f'TMAX={t1}')
    html = page.replace('__CFG__', json.dumps(cfg)).replace('__ALL__', json.dumps({'default': 'aa', 'aa': D}, separators=(',', ':'))).replace('__IMG__', b64)
    open(fn, 'w').write(html); print('wrote', fn, round(len(html) / 1e6, 2), 'MB')
write(D, T1, 'out/aa_sim.html')
# public: stop at prelims awards (all bands parked, nobody leaving yet); leaving legs and timelines are left out of the page
END = E['prelims_awards']
P = json.loads(json.dumps(D))
for e in P['entities']:   # everything stays where it is at the end (a still 'leg' after the end keeps it on the map)
    keep = [g for g in e['legs'] if g['t0'] < END - 5]
    if keep and len(keep) < len(e['legs']): last = keep[-1]['pts'][-1]; keep.append({'t0': END + 1, 't1': END + 2, 'pts': [last, last]})
    e['legs'] = keep; e.pop('timeline', None)
P['entities'] = [e for e in P['entities'] if e['legs']]
for b in P['static']['bays']:
    if b.get('t1') is not None and b['t1'] > END: b.pop('t1')
for b in P['bands']: b.pop('leaves', None)
P['trucks'] = {k: {kk: vv for kk, vv in v.items() if kk != 'out'} for k, v in P['trucks'].items()}
write(P, END, 'out/aa_sim_public.html')
