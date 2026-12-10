"""Band data for the peak parking tools: schedule order, warm-up area, finals rank, equipment vehicles, drive home."""
import csv, math, os, re
LEN = {'B': 30, 'T': 45, 'S': 75, 'C': 45, 'P': 20}; GAP = 10; UNKNOWN = 110
NAMES = {'B': 'box truck', 'T': 'pickup + trailer', 'S': 'semi', 'C': 'converted bus', 'P': 'parent car'}
HOME = (39.627, -84.261)
# approximate school-town coordinates (Oct 28); straight line x1.25 road factor, ~52 mph
TOWN = {'Monrovia': (39.578, -86.482), 'Simon Kenton': (38.951, -84.544), 'South Dearborn': (39.060, -84.920), 'Adams Central': (40.745, -84.937),
        'Owen Valley': (39.287, -86.763), 'Martha Layne Collins': (38.212, -85.223), 'Heritage': (40.975, -84.868), 'Indian Hill': (39.180, -84.334),
        'Owen County': (38.537, -84.842), 'Henry County': (38.433, -85.170), 'Colerain': (39.247, -84.598), 'Ballard': (38.290, -85.564),
        'Franklin': (39.558, -84.304), 'Taylor': (39.153, -84.744), 'Mason County': (38.641, -83.779), 'Finneytown': (39.218, -84.522),
        'Northwest': (39.260, -84.589), 'Hart County': (37.272, -85.891), 'Rowan County': (38.184, -83.432), 'Grove City Christian': (39.877, -83.093),
        'Butler Traditional': (38.175, -85.786), 'East Clinton': (39.421, -83.876), 'Batesville': (39.300, -85.222), 'Shawe Memorial': (38.757, -85.380),
        'Highlands': (39.074, -84.448), 'West Carrollton': (39.672, -84.252)}
def drive_min(s):
    la1, lo1, la2, lo2 = map(math.radians, (*HOME, *TOWN[s]))
    mi = 2 * 3958.8 * math.asin(math.sqrt(math.sin((la2 - la1) / 2) ** 2 + math.cos(la1) * math.cos(la2) * math.sin((lo2 - lo1) / 2) ** 2)) * 1.25
    return mi / 52 * 60

def load(ev, rotation=None):
    """rotation: None for the published warm-up letters, or a schedule_rotation_*.csv file with warm_up_area_rotated"""
    sched = list(csv.DictReader(open(os.path.join(ev, 'schedule.csv'))))
    area = {r['short']: r['warm_up_area'] for r in sched}
    if rotation: area = {r['short']: r['warm_up_area_rotated'] for r in csv.DictReader(open(os.path.join(ev, rotation)))}
    veh = {}
    for r in csv.DictReader(open(os.path.join(ev, 'vehicles.csv'))):
        if r['box_trucks'] == '': veh[r['short']] = None; continue
        v = 'B' * int(r['box_trucks']) + 'C' * int(r['converted_buses'] or 0) + 'T' * int(r['pickup_trailer']) + 'S' * int(r['semis'] or 0)
        v += 'P' * sum(int(w) for w in re.findall(r'(\d+) parent', r['other']))
        veh[r['short']] = v
    bands = {}
    for r in sched:
        rank = int(r.get('finals_candidate_rank') or 0) or None
        hh, mm = r['check_in'].split()[0].split(':'); ci = (int(hh) % 12 + (12 if r['check_in'].endswith('PM') else 0)) * 60 + int(mm)
        bands[r['short']] = dict(short=r['short'], area=area[r['short']], rank=rank, veh=veh[r['short']], drive=drive_min(r['short']), checkin=ci,
                                 tier='other' if not rank else ('finalist' if rank <= 10 else 'bubble'))
    return bands

def items(b): return [(k, LEN[k]) for k in b['veh']] if b['veh'] is not None else [('?', UNKNOWN)]
def run(its): return sum(l for _, l in its) + GAP * max(0, len(its) - 1)
def need(b): return run(items(b))
def tag(b): return f"{b['short']} #{b['rank']}" if b['rank'] else b['short']
