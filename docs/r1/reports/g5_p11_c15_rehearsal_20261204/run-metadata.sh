set -euo pipefail
: "${FOREST_ROW:?}"
git fetch origin
test "$(git rev-parse HEAD)" = "$PUBLISHED"
test "$(git rev-parse origin/main)" = "$PUBLISHED"
git diff --exit-code "$ACCEPTED_TIP" "$PUBLISHED" -- "$package"
git show "$PUBLISHED:docs/r1/PLAN.md" | cmp - "$OUT/published-PLAN.md"
"$PY" -B - "$OUT/published-PLAN.md" "$FOREST_ROW" "$package" <<'PY'
from pathlib import Path
import sys
from r1.c3.release import author_rows
sys.path.insert(0, sys.argv[3])
from roster import require_forest_exclusion
cells = [cell for key, cell in author_rows(Path(sys.argv[1]).read_text()) if key == sys.argv[2]]
if len(cells) != 1:
    raise SystemExit('STOP: a unique Forest Cover author decision is required')
require_forest_exclusion(cells[0])
PY
projection="$OUT/projection"
mkdir -m 700 "$projection"
while read -r digest path; do
  mkdir -p "$projection/$(dirname "$path")"
  git show "$base:$path" > "$projection/$path"
done < "$package/METADATA_SHA256SUMS"
(cd "$projection" && sha256sum -c "$OLDPWD/$package/METADATA_SHA256SUMS") > "$OUT/projection-check.txt"
cp "$OUT/published-PLAN.md" "$projection/docs/r1/PLAN.md"
printf '%s\n' 'SYNTHETIC CANARY: C15 must refuse this path' > "$projection/protected-label-canary.jsonl"
"$PY" -B "$package/roster.py" "$projection" "$FOREST_ROW" > "$OUT/roster.json"
sha256sum "$OUT/synthetic.json" "$OUT/roster.json" "$OUT/published-PLAN.md" > "$OUT/result.sha256"
