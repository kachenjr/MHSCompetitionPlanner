#!/usr/bin/env bash
# Move one event's live sites to what is on main: fast-forward live/<event-id> to main and push it (Amplify deploys that event's
# two apps). Every other event stays where it is. See docs/RELEASING.md.
#   scripts/promote.sh <event-id>            check, then push main -> live/<event-id>
#   scripts/promote.sh <event-id> --dry-run  check only
# Checks first: clean tree on main, event is active, its stamp is current, both sites build for it. © 2026 Short Guy Studios.
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"; cd "$ROOT"
ID="${1:?usage: scripts/promote.sh <event-id> [--dry-run]}"; DRY="${2:-}"
[ -f "events/$ID/event.json" ] || { echo "no events/$ID"; exit 1; }
STATUS=$(node -p "require('./events/$ID/event.json').status || 'active'")
[ "$STATUS" = active ] || { echo "$ID is $STATUS: not deployed from this repo"; exit 1; }
[ "$(git rev-parse --abbrev-ref HEAD)" = main ] || { echo "promote from main (you are on $(git rev-parse --abbrev-ref HEAD))"; exit 1; }
[ -z "$(git status --porcelain)" ] || { echo "commit or stash your changes first"; git status --short; exit 1; }

PREV="$(basename "$(readlink engine/current-event 2>/dev/null)" 2>/dev/null || true)"
trap '[ -n "$PREV" ] && node scripts/use-event.mjs "$PREV" >/dev/null' EXIT
node scripts/use-event.mjs "$ID"
node scripts/stamp.mjs --check "$ID" || { echo "-> run: node scripts/stamp.mjs $ID && git commit -am 'stamp $ID'"; exit 1; }
(cd engine/site && npx tsc -b && npx vite build >/dev/null) || { echo "public site build failed for $ID"; exit 1; }
(cd engine/internal && npm run link >/dev/null && npx tsc -p tsconfig.json && npx vite build >/dev/null) || { echo "internal site build failed for $ID"; exit 1; }
echo "builds ok for $ID"

git fetch -q origin "live/$ID" 2>/dev/null || true
if git rev-parse -q --verify "origin/live/$ID" >/dev/null; then
  git merge-base --is-ancestor "origin/live/$ID" main || { echo "live/$ID has commits that aren't on main (a hotfix?): merge it into main first"; exit 1; }
  echo "live/$ID: $(git rev-list --count "origin/live/$ID..main") new commit(s):"; git log --oneline "origin/live/$ID..main" | head -20
else
  echo "live/$ID doesn't exist yet: this creates it"
fi
[ "$DRY" = --dry-run ] && { echo "(dry run: nothing pushed)"; exit 0; }
git push origin "main:refs/heads/live/$ID"
echo "pushed main -> live/$ID: Amplify deploys $ID"
