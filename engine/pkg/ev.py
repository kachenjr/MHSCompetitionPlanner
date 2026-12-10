"""Where the pipeline reads and writes, for one event. Every script in engine/pkg imports this first.

    EVENT=<id> python3 build_site_data.py     (or no EVENT: the event engine/current-event points at; npm run event <id>)

  EV       events/<id>/                    the event folder
  CFG      events/<id>/event.json          the app's config (name, dates, domains, ...); CFG['pipeline'] = this pipeline's settings
  APP      events/<id>/app/                data the sites read (site.json, packets.json, volunteers.json, sug_open.json, crew.json, ...)
  PUBLIC   events/<id>/public/             files the sites serve (packets/, logos/, sim/, brand/, ...)
  OUT      events/<id>/out/                pipeline outputs that aren't served (plan_<PLAN>_expected.json, school_maps/, ...)
  PIPE     events/<id>/pipeline/           the event's own Python (volunteer_roles.py, its plan model) and inputs; on sys.path
  TOKENS   events/<id>/tokens/             private, not in git (the crew-page code)
  SCHOOL   school/; KML = school/kml; BASE = school/base (the aerial and its transform); SCHOOL_PUBLIC = school/public
  PLAN     the plan id (CFG['pipeline']['plan'], or PLAN=...): OUT/plan_<PLAN>_expected.json
© 2026 Short Guy Studios."""
import json, os, sys

ENGINE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ROOT = os.path.dirname(ENGINE)
_link = os.path.join(ENGINE, 'current-event')
ID = os.environ.get('EVENT') or (os.path.basename(os.path.realpath(_link)) if os.path.exists(_link) else None)
if not ID or not os.path.exists(os.path.join(ROOT, 'events', ID, 'event.json')):
    sys.exit('No event: set EVENT=<id> or run `npm run event <id>` in engine/site.')
EV = os.path.join(ROOT, 'events', ID)
CFG = json.load(open(os.path.join(EV, 'event.json')))
APP, PUBLIC, OUT, PIPE, TOKENS = (os.path.join(EV, d) for d in ('app', 'public', 'out', 'pipeline', 'tokens'))
SCHOOL = os.path.join(ROOT, 'school')
KML, BASE, SCHOOL_PUBLIC = os.path.join(SCHOOL, 'kml'), os.path.join(SCHOOL, 'base'), os.path.join(SCHOOL, 'public')
PIPELINE = CFG.get('pipeline', {})
PLAN = os.environ.get('PLAN') or PIPELINE.get('plan', 'main')
AERIAL = os.path.join(BASE, 'MHS_campus_ortho_clean.jpg')
for d in (APP, PUBLIC, OUT):
    os.makedirs(d, exist_ok=True)
if os.path.isdir(PIPE) and PIPE not in sys.path:
    sys.path.insert(0, PIPE)


def plan_file(plan=None):
    return os.path.join(OUT, f'plan_{plan or PLAN}_expected.json')


def kml(*names):
    """school/kml/<name>.json merged in order (later overlays win): kml('kml', 'kml_v4', 'kml_n10')"""
    K = {}
    for n in names:
        f = os.path.join(KML, n if n.endswith('.json') else n + '.json')
        if os.path.exists(f):
            K.update(json.load(open(f)))
    return K
