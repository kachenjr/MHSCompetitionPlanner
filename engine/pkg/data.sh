#!/usr/bin/env bash
# Rebuild everything the sites read for one event, from its plan: site data, packet maps, packets (PDFs), volunteer pages, stamp.
#   engine/pkg/data.sh                (the current event)      EVENT=<id> engine/pkg/data.sh
# The plan itself comes first and is the event's own (events/<id>/pipeline/: e.g. AA's gen_aa.py + build_aa_sim.py).
# Uses the repo's .venv when there is one. © 2026 Short Guy Studios.
set -euo pipefail
cd "$(dirname "$0")"
PY="${PYTHON:-$( [ -x ../../.venv/bin/python ] && echo ../../.venv/bin/python || echo python3)}"
"$PY" build_site_data.py
"$PY" school_maps.py
"$PY" school_packets.py
"$PY" build_volunteers.py
node ../../scripts/stamp.mjs ${EVENT:-}
