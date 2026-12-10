#!/usr/bin/env bash
# Builds both sites, serves them locally, and runs every browser test. Prints OK/FAIL lines and a total.
#   tests/run_all.sh            # build + run all
#   tests/run_all.sh codetest   # just one (no .py)
# Needs: npm ci in site/ and internal/, Python 3 with playwright (pip install playwright && playwright install chromium).
set -u
ROOT="$(cd "$(dirname "$0")/.." && pwd)"; T="$ROOT/tests"
(cd "$ROOT/site" && npx vite build >/dev/null 2>&1) || { echo "site build failed"; exit 1; }
(cd "$ROOT/internal" && npx vite build >/dev/null 2>&1) || { echo "internal build failed"; exit 1; }
for p in 4179 4181; do pid=$(lsof -t -i:$p 2>/dev/null); [ -n "$pid" ] && kill $pid; done
(cd "$ROOT/internal" && nohup npx vite preview --port 4179 --strictPort >/dev/null 2>&1 &)
(cd "$ROOT/site" && nohup npx vite preview --port 4181 --strictPort >/dev/null 2>&1 &)
sleep 4
mkdir -p "$T/shots"; cd "$T/shots"
TESTS=${1:-"e2e voltest msgtest setuptest previewtest spottest fieldtest guidetest codetest rostertest resettest jobsweep pubcheck controljobtest finalstest"}
fails=0
for t in $TESTS; do
  echo "== $t"; out=$(SHOTS="$T/shots" timeout 400 python3 "$T/$t.py" 2>&1); echo "$out" | grep -E '^(OK|FAIL)|Error'
  n=$(echo "$out" | grep -c '^FAIL'); fails=$((fails+n))
done
echo "== total FAIL: $fails"
