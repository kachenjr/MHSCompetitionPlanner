import json,sys
T=json.load(open('/tmp/times.json'))
LEN={'semi':72,'box':26,'trailer':44}
def bay(k): return sum(LEN[x] for x in k)+5*(len(k)-1)+30
def fm(t):
    t=round(t); h=10+t//60; m=t%60; return f"{h if h<=12 else h-12}:{m:02d}"
SIDES=[('Line1-N',425),('Line1-S',423),('Line2-N',445),('Line2-S',447)]
def run(names,early_leave,label,nsides=4):
    ev=[]
    for n in names:
        t=T[n]; dep=t['dep']
        if early_leave and t['cls'] in ('A','AA'): dep=t['loaded']+10
        ev.append((t['arr'],n,dep,bay(t['kinds'])))
    ev.sort()
    lanes=[{'name':s,'L':L,'occ':[],'tail':0} for s,L in SIDES[:nsides]]
    plan=[];fail=[]
    for arr,n,dep,b in ev:
        for ln in lanes:
            ln['occ']=[o for o in ln['occ'] if o[2]>arr]
            if not ln['occ']: ln['tail']=0
        cands=[]
        for ln in lanes:
            if ln['tail']+b<=ln['L'] and all(o[2]<=dep for o in ln['occ']):
                cands.append((0 if ln['occ'] else 1, ln['L']-ln['tail']-b, ln))
        if not cands: fail.append(n); continue
        cands.sort(key=lambda c:(c[0],c[1])); ln=cands[0][2]
        pos=(ln['tail'],ln['tail']+b); ln['tail']+=b; ln['occ'].append((n,pos,dep))
        plan.append((n,ln['name'],pos,arr,dep,b))
    used=sorted({p[1] for p in plan})
    print(f"\n== {label}: sides used {len(used)} {used}  unplaced {fail}")
    for n,s,pos,arr,dep,b in plan: print(f"  {n:22s} {s:8s} ft {pos[0]:>3.0f}-{pos[1]:>3.0f} from east end  in {fm(arr)}  out {fm(dep)}  bay {b} ft")
    return plan
core=['National Trail','Grant County','Alter','Grove City Christian','Franklin','Butler','Taylor','Mason County','John Hardin','Waynesville','Piqua','Fairborn','Lebanon','Olentangy']
mode=sys.argv[1] if len(sys.argv)>1 else 'all'
for n in core: print(n, bay(T[n]['kinds']))
print('total ft',sum(bay(T[n]['kinds']) for n in core))
run(core,False,'A. early trucks wait for 4:30 awards (current model)')
run(core,True,'B. early trucks leave ~10 min after loading')
run(core,True,'B3. same, only 3 sides',3)
run(core,True,'B2. same, only 2 sides',2)
run(core+['Kings','West Carrollton'],True,'C. B + Kings & W. Carrollton from the lane, 3 sides',3)

import itertools
def feasible(names,early_leave,lanesL,assign_pref=None):
    ev=[]
    for n in names:
        t=T[n]; dep=t['dep']
        if early_leave and t['cls'] in ('A','AA'): dep=t['loaded']+10
        ev.append((t['arr'],n,dep,bay(t['kinds'])))
    ev.sort(); N=len(ev); best=None
    def rec(i,lanes,plan):
        nonlocal best
        if best: return
        if i==N: best=list(plan); return
        arr,n,dep,b=ev[i]
        for k,(occ,tail) in enumerate(lanes):
            occ2=[o for o in occ if o[2]>arr]; tail2=tail if occ2 else 0
            if tail2+b<=lanesL[k] and all(o[2]<=dep for o in occ2):
                nl=list(lanes); nl[k]=(occ2+[(n,tail2,dep)],tail2+b)
                plan.append((n,k,tail2,tail2+b,arr,dep)); rec(i+1,nl,plan); plan.pop()
    rec(0,[([],0) for _ in lanesL],[])
    return best
for lbl,el in (('A awards-wait',False),('B leave-after-loading',True)):
    p=feasible(core,el,[425,423])
    print('\n2 sides,',lbl,':','FEASIBLE' if p else 'not feasible')
    if p:
        for n,k,a,b,arr,dep in p: print(f"  {n:22s} {['Row1-N','Row1-S'][k]} {a:>3.0f}-{b:>3.0f}  in {fm(arr)} out {fm(dep)}")
p=feasible(core+['Kings','West Carrollton'],True,[425,423]); print('\n2 sides + Kings/WC, B:', 'FEASIBLE' if p else 'not feasible')

print('\nsensitivity (1 double row = 2 sides):')
base=dict(T)
for extra in (30,35,40):
    for delay in (0,10,20,30):
        def bay(k,extra=extra): return sum(LEN[x] for x in k)+5*(len(k)-1)+extra
        globals()['bay']=bay
        for n in T: 
            if T[n]['cls'] in('A','AA'): T[n]['loaded_orig']=T[n].get('loaded_orig',T[n]['loaded'])
        for n in T:
            if 'loaded_orig' in T[n]: T[n]['loaded']=T[n]['loaded_orig']+delay
        ok=feasible(core,True,[425,423]); ok2=feasible(core+['Kings','West Carrollton'],True,[425,423])
        print(f"  work space {extra} ft, early trucks leave {10+delay} min after loading: core {'OK' if ok else 'NO'} | +Kings/WC {'OK' if ok2 else 'NO'}")
for n in T:
    if 'loaded_orig' in T[n]: T[n]['loaded']=T[n]['loaded_orig']
globals()['bay']=lambda k: sum(LEN[x] for x in k)+5*(len(k)-1)+30
p=feasible(core+['Kings','West Carrollton'],True,[425,423])
for n,k,a,b,arr,dep in p: print(f"  KW {n:22s} {['Row1-N','Row1-S'][k]} {a:>3.0f}-{b:>3.0f}  in {fm(arr)} out {fm(dep)}")

p=feasible(core,True,[425,423])
out=[]
for n,k,a,b,arr,dep in p:
    t=T[n]; out.append({'band':n,'side':['N','S'][k],'a':a,'b':b,'arr':arr,'dep':dep,'kinds':t['kinds'],'cls':t['cls'],'perform':t['perform'],'loaded':t['loaded'],'model_dep':t['dep']})
json.dump(out,open('/tmp/plan1row.json','w'))
