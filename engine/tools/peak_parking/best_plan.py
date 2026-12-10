"""Best-case peak parking assignment: everyone fits, as few shared lanes as possible, likely finalists where they can stay all day.
   python3 tools/peak_parking/best_plan.py <event_dir> <out.json> [schedule_rotation_X.csv] [title]
Rules (Jarrett, Oct 27-28): A/B warm-up bands park in Lots A/B, C bands in Lot C; Hart County in the lane behind the school.
Likely finalists and bubble bands (#1-13) of A/B prefer Lot A; others prefer Lot B. Shared lanes pair bands with a similar
drive home (they'll likely leave together) and never a likely finalist with a non-finalist. In Lot C finalists sit at the
north end and likely leavers near the Gate D exit (south). Bands with no vehicle info get lanes with some slack."""
import json, math, os, random, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from lanes import lot_a, lot_b, lot_c
from bands import load, items, run, need, GAP

def split2(its, lens):
    """one band over two files: greedy balance, biggest first; returns per-file runs"""
    fs = [[], []]
    for k, l in sorted(its, key=lambda t: -t[1]):
        j = min((0, 1), key=lambda j: (run(fs[j] + [(k, l)]) - lens[j]))
        fs[j].append((k, l))
    return [run(f) for f in fs]

def lane_over(L, bs):
    """ft past the end of the lane (0 = fits)"""
    if not bs: return 0
    lens = [f[2] for f in L.files]
    if len(lens) == 1:
        if len(bs) > 2: return 999
        return max(0, sum(need(b) for b in bs) + GAP * (len(bs) - 1) - lens[0])
    if len(bs) > 2: return 999
    if len(bs) == 1:
        return sum(max(0, r - l) for r, l in zip(split2(items(bs[0]), lens), lens))
    a, b = sorted(bs, key=need, reverse=True); la, lb = sorted(lens, reverse=True)
    return max(0, need(a) - la) + max(0, need(b) - lb)

def cost(assign, lanes, side):
    c = 0
    for i, L in enumerate(lanes):
        bs = assign[L.id]
        if len(bs) > 2: c += 1e6
        c += 1000 * lane_over(L, bs)
        if len(bs) == 2:
            a, b = bs; c += 100
            c += 0.3 * abs(a['drive'] - b['drive'])
            if (a['tier'] == 'other') != (b['tier'] == 'other'): c += 60
        slack = (min(f[2] for f in L.files) * len(L.files)) - sum(need(b) for b in bs) - GAP * max(0, len(bs) - 1)
        for b in bs:
            if b['veh'] is None and slack < 25: c += 20
            if side == 'AB':
                inA = L.id.startswith('A')
                if b['tier'] == 'finalist' and not inA: c += 80
                if b['tier'] == 'bubble' and not inA: c += 15
                if b['tier'] == 'other' and inA: c += 12
            else:
                north = i / max(1, len(lanes) - 1)
                c += (1 - north) * 8 if b['tier'] != 'other' else north * 4
    return c

def solve(bs, lanes, side, seed=1, iters=60000):
    rnd = random.Random(seed)
    ids = [L.id for L in lanes]; assign = {i: [] for i in ids}
    for b in sorted(bs, key=need, reverse=True):          # greedy start: first lane with room
        tgt = min(ids, key=lambda i: (len(assign[i]), lane_over(next(L for L in lanes if L.id == i), assign[i] + [b])))
        assign[tgt].append(b)
    cur = cost(assign, lanes, side); best, bestc = {k: list(v) for k, v in assign.items()}, cur
    T = 50.0
    for it in range(iters):
        T = 50.0 * (1 - it / iters) + 0.05
        a, b = rnd.sample(ids, 2)
        if not assign[a]: continue
        x = rnd.choice(assign[a]); new = {k: list(v) for k, v in assign.items()}
        if assign[b] and rnd.random() < 0.5:
            y = rnd.choice(assign[b]); new[a].remove(x); new[b].remove(y); new[a].append(y); new[b].append(x)
        else:
            new[a].remove(x); new[b].append(x)
        nc = cost(new, lanes, side)
        if nc < cur or rnd.random() < math.exp((cur - nc) / T):
            assign, cur = new, nc
            if cur < bestc: best, bestc = {k: list(v) for k, v in assign.items()}, cur
    return best, bestc

def order(bs):
    """front of a single-file lane leaves first: non-finalists before finalists, then the longer drive home"""
    return sorted(bs, key=lambda b: (b['tier'] != 'other', -b['drive']))

STACK = 20     # Lot C: room between two vehicles stacked front to back in one stall (Jarrett, Oct 28)

def c_files(b, length):
    """split a band's vehicles over as few stall strips as possible; each strip holds a stack with STACK ft between vehicles"""
    its = sorted(items(b), key=lambda t: -t[1])
    for nf in range(1, len(its) + 1):
        fs = [[] for _ in range(nf)]
        for k, l in its:
            j = min(range(nf), key=lambda j: sum(x[1] for x in fs[j]) + STACK * len(fs[j]))
            fs[j].append((k, l))
        if all(sum(x[1] for x in f) + STACK * (len(f) - 1) <= length for f in fs): return fs
    return [[x] for x in its]

LONG = 45      # pickup + trailer or longer: "longer trucks" that get their own stall when there's room

def c_split(b, nf):
    """a band's vehicles over exactly nf stalls, balanced, first in parks deepest (at the grass)"""
    fs = [[] for _ in range(nf)]
    for k, l in sorted(items(b), key=lambda t: -t[1]):
        j = min(range(nf), key=lambda j: sum(x[1] for x in fs[j]) + STACK * len(fs[j]))
        fs[j].append((k, l))
    return fs

def plan_c(bands, strips, widen=True):
    """Contiguous stalls in arrival order: trucks run down the east side to the farthest free stall, so the first band in
    takes the south end and later bands fill north (as in the Oct 24 sim; the app should assign "next farthest free" on arrival).
    Each band gets as few stalls as fit (1-2 vehicles stacked in one); spare stalls then go to bands with several longer
    vehicles so they sit side by side (Jarrett, Oct 28). Short partial stalls at the ends stay spare."""
    full = [S for S in strips if S.files[0][2] >= 110]      # south to north; shorter end stalls stay spare
    L = min(S.files[0][2] for S in full)
    n = {b['short']: len(c_files(b, L)) for b in bands}
    spare = len(full) - sum(n.values())
    if widen:
        longs = {b['short']: sum(1 for _, l in items(b) if l >= LONG) for b in bands if b['veh'] is not None}
        while spare > 0:
            cand = [s for s in longs if longs[s] > n[s]]
            if not cand: break
            s = max(cand, key=lambda s: (longs[s] - n[s], longs[s]))   # most long vehicles still stacked
            n[s] += 1; spare -= 1
    out, i = [], 0
    for b in sorted(bands, key=lambda b: b['checkin']):
        k = n[b['short']]; ids = [S.id for S in full[i:i + k]]
        out.append({'band': b['short'], 'stalls': ids, 'files': [[kk for kk, _ in f] for f in c_split(b, k)]}); i += k
    return out, spare

if __name__ == '__main__':
    ev, out = sys.argv[1], sys.argv[2]; rot = sys.argv[3] if len(sys.argv) > 3 and sys.argv[3] != '-' else None
    title = sys.argv[4] if len(sys.argv) > 4 else ('best case, warm-up cycle rotated' if rot else 'best case, published warm-ups')
    B = load(ev, rot)
    behind = ['Hart County']
    ab = [b for s, b in B.items() if b['area'] in 'AB' and s not in behind]
    cc = [b for s, b in B.items() if b['area'] == 'C' and s not in behind]
    LAB = lot_a() + lot_b(); LC = lot_c()[0]
    best_ab = min((solve(ab, LAB, 'AB', seed=s) for s in range(6)), key=lambda r: r[1])
    lotc, spare = plan_c(cc, LC)
    if spare < 0: print(f'!! Lot C is {-spare} stall(s) short')
    lanes = {k: [b['short'] for b in order(v)] for k, v in best_ab[0].items()}
    A = {'_title': title, 'rotation': rot, 'lanes': lanes, 'lotC': lotc, 'behind': behind,
         '_note': 'Generated by tools/peak_parking/best_plan.py; edit by hand if needed and re-render with peak_map.py.'}
    json.dump(A, open(out, 'w'), indent=2)
    shared = sum(len(v) == 2 for v in lanes.values()); over = sum(lane_over(L, best_ab[0][L.id]) for L in LAB)
    print(f'{out}: A/B {len(ab)} bands, shared lanes {shared}, over {over:.0f} ft | Lot C {len(cc)} bands in {len(LC) - spare}/{len(LC)} stalls')
    for k, v in lanes.items(): print('  ', k, ' + '.join(v))
    for c in lotc: print('  ', '+'.join(c['stalls']), c['band'], c['files'])
