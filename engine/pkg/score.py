"""Scorecard for the plan runs (out/plan_<PLAN>_expected.json from gen_plans.py).
usage: python score.py [plan ...]      -> prints the scorecard, writes out/scorecard.json
Measures (all from the animation output, sampled every 6 s, 10:00 am - 10:40 pm):
  1. Student / spectator-car crossover: a MOVING spectator car (in the lots, not on Belvo/Gebhart) within 15 ft of a band group's edge
     (walking or standing at its trucks) -> unique car-band encounters, car-minutes near students; split handicap / regular, by place and time.
     Also: moving cars passing within 10 ft of a truck work area while that band's trucks are parked (kids load/unload there).
  2. Traffic flow / how hard to manage: vehicles through each control point per 15 min by type, 15-min windows where cars and trucks/buses
     share a point, car-vs-truck/bus close interactions (both moving within 25 ft), staffer holds the generator needed for early trucks,
     estimated exit queue at the gates after the evening awards (500 cars/hr per outbound lane).
  3. Second-half parking: stalls open by time, evening peak occupancy, time the lot fills, cars sent to grass/street, sensitivity to demand."""
import json, math, sys, os
import numpy as np
DT=0.1; TT=np.arange(0,760,DT); NT=len(TT)
def fm(t): t=int(round(t)); return f"{(10+t//60-1)%12+1}:{t%60:02d}"
def sample(e):
    """x,y arrays (NaN when absent) and moving flag on the TT grid"""
    x=np.full(NT,np.nan); y=np.full(NT,np.nan); mv=np.zeros(NT,bool); L=e['legs']
    for j,g in enumerate(L):
        p=np.array(g['pts'],float); i0=int(np.ceil(g['t0']/DT)); i1=int(np.floor(g['t1']/DT))
        if len(p)>1:
            seg=np.hypot(*np.diff(p,axis=0).T); cum=np.r_[0,np.cumsum(seg)]
            if i1>=i0 and cum[-1]>0:
                f=(TT[i0:i1+1]-g['t0'])/max(1e-9,g['t1']-g['t0'])*cum[-1]
                x[i0:i1+1]=np.interp(f,cum,p[:,0]); y[i0:i1+1]=np.interp(f,cum,p[:,1]); mv[i0:i1+1]=True
        # stationary until the next leg starts
        nxt=L[j+1]['t0'] if j+1<len(L) else g['t1']
        k0=i1+1; k1=int(np.floor(nxt/DT)) if j+1<len(L) else i1
        if k1>=k0: x[k0:k1+1]=p[-1,0]; y[k0:k1+1]=p[-1,1]
    return x,y,mv
GEB=np.array([(1566,404),(1564,364),(1559,297),(1547,168),(1521,-181),(1500,-462),(1484,-685),(1470,-870),(1448,-1180),(1438,-1321)],float)
def seg_dist(px,py,A,B):
    dx,dy=B[0]-A[0],B[1]-A[1]; t=np.clip(((px-A[0])*dx+(py-A[1])*dy)/(dx*dx+dy*dy),0,1); return np.hypot(px-(A[0]+t*dx),py-(A[1]+t*dy))
def on_public(x,y):
    d=np.min([seg_dist(x,y,GEB[i],GEB[i+1]) for i in range(len(GEB)-1)],axis=0)
    return (y>372)|(y<-1235)|(d<25)
def poly_dist(px,py,P):
    P=np.array(P,float); d=np.min([seg_dist(px,py,P[i],P[(i+1)%len(P)]) for i in range(len(P))],axis=0)
    # inside test (convex quad)
    ins=np.ones_like(px,bool); sgn=None
    for i in range(len(P)):
        a=P[i]; b=P[(i+1)%len(P)]; c=(b[0]-a[0])*(py-a[1])-(b[1]-a[1])*(px-a[0])
        s=np.sign(c); sgn=s if sgn is None else sgn; ins&=(s==sgn)|(s==0)
    return np.where(ins,0,d)
_DR=np.array([(398,170),(406,148),(430,110),(470,45),(516,-31),(558,-104),(573,-188),(606,-232)],float)
def _ddrive(x,y): return np.min([seg_dist(x,y,_DR[i],_DR[i+1]) for i in range(len(_DR)-1)],axis=0)
PLACES=[('Gate A / west lane',lambda x,y:(x<95)&(y>-200)),('Gate B drive / gap',lambda x,y:(x>=370)&(x<=470)&(y>=100)),
        ('drive / sidewalk south of the sign',lambda x,y:(y<100)&(_ddrive(x,y)<32)),
        ('Lot A',lambda x,y:(x>=95)&(x<370)&(y>=195)),('Lot B upper aisles (Lanes 1-4)',lambda x,y:(x>=95)&(x<480)&(y>=-25)&(y<195)),
        ('truck rows / Lane 5-6 aisles',lambda x,y:(x>=95)&(x<600)&(y>=-160)&(y<-25)),('handicap aisles (Lanes 7-8)',lambda x,y:(x>=95)&(x<620)&(y<-160))]
def place(x,y):
    for n,f in PLACES:
        if f(np.array([x]),np.array([y]))[0]: return n
    return 'other'
CTRL={'Gate A':('h',364,40,100),'Gate B':('h',345,385,445),'gap (Lane 1 aisle / sign)':('v',380,120,200),'west lane (south of Lane 1)':('h',120,50,95),
      'drive south of the sign':('h',60,430,520),'Gate C (Lot C)':('h',360,1150,1200),'Gate D':('v',1480,-260,-215),'Gate E (bus lot)':('v',1400,-1290,-1235)}
def crossings(x,y,line):
    kind,c,lo,hi=line; a=y if kind=='h' else x; b=x if kind=='h' else y
    s=np.sign(a-c); ok=~np.isnan(a)
    ch=np.where(ok[1:]&ok[:-1]&(s[1:]!=s[:-1])&(s[1:]!=0)&(b[1:]>=lo)&(b[1:]<=hi))[0]
    return TT[ch+1]
def score(path):
    d=json.load(open(path)); S=d['static']; E=d['entities']
    cars=[e for e in E if e['kind']=='car']; bands=[e for e in E if e['kind']=='band' and 'host' not in e['name']]; props=[e for e in E if e['kind']=='props']
    big=[e for e in E if e['kind'] in('truck','bus')]
    smp={id(e):sample(e) for e in cars+bands+props+big}
    # ---------- 1. crossover ----------
    enc={}; carmin=0.0; carmin_hc=0.0; byplace={}; bytime={}
    BX=np.array([smp[id(b)][0] for b in bands]); BY=np.array([smp[id(b)][1] for b in bands]); BM=np.array([smp[id(b)][2] for b in bands])
    BR=np.array([math.sqrt(b.get('students',100))*0.9 for b in bands])[:,None]
    PX=np.array([smp[id(p)][0] for p in props]); PY=np.array([smp[id(p)][1] for p in props])
    near_any=np.zeros(NT,int)
    for c in cars:
        x,y,mv=smp[id(c)]; act=mv&~np.isnan(x)
        if not act.any(): continue
        idx=np.where(act)[0]; idx=idx[~on_public(x[idx],y[idx])]
        if not len(idx): continue
        dx=BX[:,idx]-x[idx]; dy=BY[:,idx]-y[idx]; dist=np.hypot(dx,dy)-BR
        hit=(dist<15)&~np.isnan(dist)
        pdist=np.hypot(PX[:,idx]-x[idx],PY[:,idx]-y[idx]); phit=(pdist<8+15)&~np.isnan(pdist)
        anyhit=hit.any(0)|phit.any(0)
        if anyhit.any():
            m=anyhit.sum()*DT; carmin+=m; carmin_hc+=m if c.get('hc') else 0; near_any[idx[anyhit]]+=1
            for bi in np.where(hit.any(1))[0]:
                k=(c['name'],bands[bi]['name']); ii=idx[hit[bi]][0]
                enc[k]={'t':float(TT[ii]),'hc':bool(c.get('hc')),'walking':bool(BM[bi,ii]),'place':place(x[ii],y[ii])}
            for pi in np.where(phit.any(1))[0]:
                k=(c['name'],props[pi]['name']); ii=idx[phit[pi]][0]
                enc[k]={'t':float(TT[ii]),'hc':bool(c.get('hc')),'walking':True,'place':place(x[ii],y[ii]),'props':True}
    for k,v in enc.items():
        byplace[v['place']]=byplace.get(v['place'],0)+1; h=fm(v['t']).split(':')[0]+(' pm' if v['t']>=120 else ' am'); bytime[h]=bytime.get(h,0)+1
    # trucks-at-work areas: bay polygon of a band while its trucks are parked (arrival .. departure)
    work=[]
    for b in S['bays']:
        if b.get('style')!='truck': continue
        nm=b['name'].split(' (evening)')[0]
        if nm.startswith('C') and nm[1:2].isdigit(): nm=nm.split(' ',1)[1]
        if nm.startswith('Lakota'): nm='Lakota West'
        tr=d['trucks'].get(nm)
        if tr: work.append((nm,b['pts'],tr['in'],tr['out']))
    workpass={}
    for c in cars:
        x,y,mv=smp[id(c)]; act=mv&~np.isnan(x)
        if not act.any(): continue
        idx=np.where(act)[0]
        for nm,P,t0,t1 in work:
            sel=idx[(TT[idx]>=t0)&(TT[idx]<=t1)]
            if not len(sel): continue
            dd=poly_dist(x[sel],y[sel],P)
            if (dd<10).any():
                ii=sel[dd<10][0]; workpass[(c['name'],nm)]={'t':float(TT[ii]),'hc':bool(c.get('hc')),'place':place(x[ii],y[ii]),'row':c.get('row','')}
    # ---------- 2. traffic ----------
    flow={}
    for nm,line in CTRL.items():
        bins={}
        for e in cars+big:
            x,y,_=smp[id(e)]; cls='car' if e['kind']=='car' else ('bus' if e['kind']=='bus' else 'truck')
            for t in crossings(x,y,line):
                b=int(t//15); bins.setdefault(b,{'car':0,'truck':0,'bus':0}); bins[b][cls]+=1
        peak_car=max([v['car'] for v in bins.values()] or [0]); pk=max(bins.items(),key=lambda kv:kv[1]['car'])[0] if bins else 0
        mixed=sorted(b for b,v in bins.items() if v['car']>=10 and (v['truck']+v['bus'])>=2)
        flow[nm]={'cars_total':sum(v['car'] for v in bins.values()),'trucks_total':sum(v['truck'] for v in bins.values()),'buses_total':sum(v['bus'] for v in bins.values()),
                  'peak_cars_15min':peak_car,'peak_at':fm(pk*15),'mixed_windows':len(mixed),'mixed_at':[fm(b*15) for b in mixed][:10]}
    # car vs truck/bus interactions (both moving, centres within 25 ft, off public roads)
    inter={}
    BIGX=np.array([smp[id(e)][0] for e in big]); BIGY=np.array([smp[id(e)][1] for e in big]); BIGM=np.array([smp[id(e)][2] for e in big])
    for c in cars:
        x,y,mv=smp[id(c)]; idx=np.where(mv&~np.isnan(x))[0]
        if not len(idx): continue
        idx=idx[~on_public(x[idx],y[idx])]
        if not len(idx): continue
        dd=np.hypot(BIGX[:,idx]-x[idx],BIGY[:,idx]-y[idx]); hit=(dd<25)&BIGM[:,idx]
        for vi in np.where(hit.any(1))[0]:
            ii=idx[hit[vi]][0]; inter[(c['name'],big[vi]['name'])]={'t':float(TT[ii]),'place':place(x[ii],y[ii]),'veh':big[vi]['name']}
    # exit queue after the evening awards: cars reaching each gate outbound, fluid queue at 500/hr per outbound lane
    LANES={'Gate A':1,'Gate B':2}; queue={}
    for g,lan in LANES.items():
        line=CTRL[g]; arr=[]
        for c in cars:
            x,y,_=smp[id(c)]
            for t in crossings(x,y,line):
                i=int(round(t/DT));
                if i>0 and not np.isnan(y[i-1]) and y[i]>y[i-1] and t>=S['awards'][1]: arr.append(t)
        arr=np.sort(arr); q=0; qmax=0; last=None; rate=500*lan/60.0
        for t0 in np.arange(S['awards'][1],S['awards'][1]+90,0.5):
            q=max(0,q+np.sum((arr>=t0)&(arr<t0+0.5))-rate*0.5); qmax=max(qmax,q)
            if q>0: last=t0
        queue[g]={'cars_out':int(len(arr)),'max_queue':int(round(qmax)),'clear_by':fm(last+0.5) if last else fm(S['awards'][1]),'lanes':lan}
    # ---------- 3. parking ----------
    cl=d['carlog']; occ=lambda t:sum(1 for a,l,r,h in cl if a<=t<l)
    ov=[a for a,l in d['grasslog']]+[a for a,l in d['streetlog']]
    caps=S['spec_caps']; peak=max((occ(t),t) for t in np.arange(420,700,5))
    lotA=max(sum(1 for a,l,r,h in cl if a<=t<l and r.startswith('A')) for t in np.arange(420,700,5))
    hc_peak=max(sum(1 for a,l,r,h in cl if a<=t<l and h) for t in np.arange(420,700,5))
    res=sum(1 for a,l,r,h in cl if r=='B7Nr')
    out={'plan':S['plan'],'title':S['scenario'],
      'crossover':{'car_band_encounters':len(enc),'hc_encounters':sum(v['hc'] for v in enc.values()),'walking':sum(v['walking'] for v in enc.values()),
                   'car_minutes_near_students':round(carmin,1),'hc_car_minutes':round(carmin_hc,1),'by_place':byplace,'by_hour':bytime,
                   'cars_past_working_trucks':len(workpass),'hc_past_working_trucks':sum(v['hc'] for v in workpass.values()),
                   'working_trucks_by_place':{p:sum(1 for v in workpass.values() if v['place']==p) for p in set(v['place'] for v in workpass.values())},
                   'working_trucks_by_row':{p:sum(1 for v in workpass.values() if v['row']==p) for p in set(v['row'] for v in workpass.values())},
                   'working_trucks_by_hour':{h:sum(1 for v in workpass.values() if fm(v['t']).split(':')[0]==h) for h in sorted(set(fm(v['t']).split(':')[0] for v in workpass.values()))},
                   'hc_by_hour':{h:sum(1 for v in enc.values() if v['hc'] and fm(v['t']).split(':')[0]==h) for h in sorted(set(fm(v['t']).split(':')[0] for v in enc.values()))},
                   'examples':sorted([(fm(v['t']),k[0],k[1],v['place']) for k,v in enc.items()])[:20]},
      'traffic':{'control_points':flow,'car_truck_bus_interactions':len(inter),'interactions_by_place':{p:sum(1 for v in inter.values() if v['place']==p) for p in set(v['place'] for v in inter.values())},
                 'interaction_examples':sorted([(fm(v['t']),k[0],v['veh'],v['place']) for k,v in inter.items()])[:15],
                 'early_truck_holds':len(S.get('holds',[])),'hold_minutes':0.5*len(S.get('holds',[])),'exit_queue':queue,'notes':S.get('notes',[]),
                 'last_early_truck_out':fm(max(S['early_dep'].values())),'row1_opens':fm(S['row1_opens']) if S.get('row1_opens') else None},
      'parking':{'regular_day':caps['regular'],'regular_evening':caps['regular']+caps['evening_extra'],'handicap':caps['hc'],'handicap_reserve':caps['hc_reserve'],
                 'peak_occupancy':peak[0],'peak_at':fm(peak[1]),'lot_A_peak':lotA,'hc_peak':hc_peak,'reserve_hc_used':res,
                 'lot_full_at':fm(S['cars']['full_at']) if S['cars'].get('full_at') else None,'overflow_cars':len(ov),'cars_total':S['cars']['total'],
                 'sensitivity':S.get('sensitivity',{}),'occupancy_curve':[(fm(t),occ(t)) for t in range(60,720,30)]},
      'buses':{'bus_lot_bays':S['buslot_cap'],'south_row':S['buslot_south_row'],'north_row_buses':S['north_row_buses'],'overflow':S['overflow_buses']}}
    return out
if __name__=='__main__':
    plans=sys.argv[1:] or ['north_a','north_b','south','south_v2']
    import ev
    res={p:score(ev.plan_file(p)) for p in plans}
    json.dump(res,open(f'{ev.OUT}/scorecard.json','w'),indent=1)
    for p,r in res.items():
        c=r['crossover']; t=r['traffic']; k=r['parking']
        print(f"\n=== {r['title']}")
        print(f" crossover: {c['car_band_encounters']} car-band encounters ({c['hc_encounters']} handicap, {c['walking']} while walking), {c['car_minutes_near_students']} car-min near students; "
              f"cars past working trucks {c['cars_past_working_trucks']} ({c['hc_past_working_trucks']} HC)")
        print('   by place:',c['by_place'],' | past trucks:',c['working_trucks_by_place'],c['working_trucks_by_row'],c['working_trucks_by_hour'],' hc enc by hour',c['hc_by_hour'])
        print(f" traffic: car-truck/bus interactions {t['car_truck_bus_interactions']} {t['interactions_by_place']}; holds {t['early_truck_holds']}; last early truck {t['last_early_truck_out']}; Row1 {t['row1_opens']}")
        for nm,v in t['control_points'].items(): print(f"   {nm:28s} cars {v['cars_total']:4d} trucks {v['trucks_total']:3d} buses {v['buses_total']:3d} peak {v['peak_cars_15min']:3d}/15min @{v['peak_at']} mixed {v['mixed_windows']} {v['mixed_at']}")
        print('   exit queue:',t['exit_queue'],t['notes'])
        print(f" parking: day {k['regular_day']} / evening {k['regular_evening']} + HC {k['handicap']} (+{k['handicap_reserve']} reserve); peak {k['peak_occupancy']} @{k['peak_at']}; Lot A peak {k['lot_A_peak']}; full {k['lot_full_at']}; overflow {k['overflow_cars']}; sens {k['sensitivity']}")
        print(' buses:',r['buses'])
