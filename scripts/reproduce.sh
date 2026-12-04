#!/usr/bin/env bash
# One command to re-derive every reported table that does not need the models to run again.
#
#   scripts/reproduce.sh                       # environment report, dataset check, re-analysis of the stored final run
#   scripts/reproduce.sh --tests               # also run the offline test suite and ruff
#   scripts/reproduce.sh --sweep               # also redo the Tier 1 threshold sweep (a few minutes)
#   scripts/reproduce.sh --run <dir>           # another stored run (default: backend/eval/results_gate/20261011_final)
#   scripts/reproduce.sh --baselines <dir>     # also re-derive the baseline comparison from a stored run's cached descriptors
#   scripts/reproduce.sh --full-eval <out>     # HEAVY: rerun the whole gate on the dataset (about 90 min, CPU bound)
#
# It never modifies stored results: the stored run is copied to backend/eval/reproduced/<name> and re-analysed there,
# then the headline numbers are compared with the stored summary.json. Needs the backend venv (backend/venv).
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
BACKEND="$ROOT/backend"
if [ -x "$BACKEND/venv/Scripts/python.exe" ]; then PY="$BACKEND/venv/Scripts/python.exe"; else PY="$BACKEND/venv/bin/python"; fi

RUN="$BACKEND/eval/results_gate/20261011_final"
DO_TESTS=0; DO_SWEEP=0; FULL_OUT=""; BASELINES=""
while [ $# -gt 0 ]; do
  case "$1" in
    --tests) DO_TESTS=1 ;;
    --sweep) DO_SWEEP=1 ;;
    --run) RUN="$(cd "$2" && pwd)"; shift ;;
    --baselines) BASELINES="$(cd "$2" && pwd)"; shift ;;
    --full-eval) FULL_OUT="$2"; shift ;;
    -h|--help) sed -n 2,13p "${BASH_SOURCE[0]}"; exit 0 ;;
    *) echo "unknown option: $1" >&2; exit 2 ;;
  esac
  shift
done

step() { printf '\n== %s\n' "$*"; }

step "1. Environment"
cd "$BACKEND"
"$PY" - <<'PYEOF'
import platform, shutil, sys
print("python", sys.version.split()[0], platform.platform())
for name in ("torch", "cv2", "numpy", "open_clip", "transformers"):
    try:
        mod = __import__(name)
        print(f"{name:13s}", getattr(mod, "__version__", "?"))
    except Exception as exc:  # report, do not fail
        print(f"{name:13s} MISSING ({exc.__class__.__name__})")
free = shutil.disk_usage(".").free / 1e9
print(f"free disk     {free:.1f} GB" + ("   <-- low: ask before any download" if free < 25 else ""))
PYEOF

step "2. Dataset layout and labels"
"$PY" -m eval.gate_eval --dataset "$ROOT/dataset" --validate

if [ -n "$FULL_OUT" ]; then
  step "3. HEAVY: full gate evaluation into $FULL_OUT (resumable; one heavy job at a time)"
  "$PY" -u -m eval.gate_eval --dataset "$ROOT/dataset" --out "$FULL_OUT" --resume --reuse-registry --order priority --sweep
  RUN="$FULL_OUT"
fi

NAME="$(basename "$RUN")"
REPRO="$BACKEND/eval/reproduced/$NAME"
step "3. Re-analyse stored run '$NAME' into $REPRO"
mkdir -p "$REPRO"
cp "$RUN/runs.jsonl" "$RUN/meta.json" "$REPRO/"
ARGS=(--analyze-only "$REPRO" --dataset "$ROOT/dataset")
[ "$DO_SWEEP" = 1 ] && ARGS+=(--sweep)
"$PY" -m eval.gate_eval "${ARGS[@]}" > "$REPRO/analyze.log"
tail -n 3 "$REPRO/analyze.log"

step "4. Headline numbers: reproduced versus stored"
"$PY" - "$RUN" "$REPRO" <<'PYEOF'
import json, os, sys
stored_dir, repro_dir = sys.argv[1:3]
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(".")), "docs", "tools"))
def load(d):
    p = os.path.join(d, "summary.json")
    return json.load(open(p)) if os.path.exists(p) else None
a, b = load(stored_dir), load(repro_dir)
if not a or not b:
    print("summary.json missing in one of the folders; compare summary.md by hand"); sys.exit(0)
def flat(d, prefix=""):
    out = {}
    for k, v in d.items():
        if isinstance(v, dict): out.update(flat(v, f"{prefix}{k}."))
        elif isinstance(v, (int, float)): out[f"{prefix}{k}"] = v
    return out
fa, fb = flat(a), flat(b)
diff = {k: (fa[k], fb[k]) for k in fa if k in fb and abs(fa[k] - fb[k]) > 1e-9}
print(f"{len(fa)} numeric fields compared, {len(diff)} differ")
for k, (x, y) in list(diff.items())[:15]:
    print(f"  {k}: stored {x} reproduced {y}")
print("OK: reproduction matches the stored run" if not diff else "CHECK: differences above (timings and label fixes may legitimately differ)")
PYEOF

# Full tables, compared ignoring row order (ties may sort differently) and the first line (timestamp).
for f in summary.md failures.csv per_candidate.csv; do
  if [ -f "$RUN/$f" ] && [ -f "$REPRO/$f" ]; then
    a="$(sed 1d "$RUN/$f" | sort | md5sum | cut -c1-12)"; b="$(sed 1d "$REPRO/$f" | sort | md5sum | cut -c1-12)"
    if [ "$a" = "$b" ]; then echo "  $f: identical"; else echo "  $f: DIFFERENT (stored $a, reproduced $b)"; fi
  fi
done

step "5. Collect numbers for the front end, deck and report"
"$PY" "$ROOT/docs/tools/collect_numbers.py" "$REPRO" "$REPRO/deck_data.json" > /dev/null
echo "wrote $REPRO/deck_data.json"

if [ -n "$BASELINES" ]; then
  step "5b. Baseline comparison re-evaluated from the cached descriptors in $BASELINES"
  BREPRO="$BACKEND/eval/reproduced/baselines_$(basename "$BASELINES")"
  mkdir -p "$BREPRO/_cache"
  cp "$BASELINES/_cache/"*.pkl "$BREPRO/_cache/"
  NEGARG=()
  if [ -f "$BASELINES/_cache/negatives.pkl" ] && [ -d "$ROOT/dataset_negatives" ]; then NEGARG=(--negatives-dir "$ROOT/dataset_negatives"); fi
  "$PY" -m eval.baselines_eval --dataset "$ROOT/dataset" --out "$BREPRO" --evaluate-only "${NEGARG[@]}" > "$BREPRO/evaluate.log" 2>&1
  for f in baselines_summary.md per_suspect_scores.csv; do
    a="$(sed 1d "$BASELINES/$f" | sort | md5sum | cut -c1-12)"; b="$(sed 1d "$BREPRO/$f" | sort | md5sum | cut -c1-12)"
    if [ "$a" = "$b" ]; then echo "  $f: identical"; else echo "  $f: DIFFERENT (stored $a, reproduced $b)"; fi
  done
fi

if [ "$DO_TESTS" = 1 ]; then
  step "6. Offline tests and lint"
  "$PY" -m pytest -q
  "$PY" -m ruff check app eval tests --select F,E9 || true
fi

step "Done. Nothing stored was modified; outputs are in $REPRO"
