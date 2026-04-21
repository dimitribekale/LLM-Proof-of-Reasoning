from dotenv import load_dotenv
load_dotenv()

import argparse, json, time
from pathlib import Path
from core.ledger import set_db
from core.config import load as load_cfg
from eval.gaia import load
from eval.runner import run_por_injected, run_baseline_injected, run_por_clean
from eval.metrics import compute_por_injected, compute_clean, print_report

RUNS_DIR = Path("runs")
RUNS_DIR.mkdir(exist_ok=True)

parser = argparse.ArgumentParser()
parser.add_argument("--config", default=None,       help="Path to YAML config (configs/*.yaml)")
parser.add_argument("--n",      type=int,            help="Override number of questions")
parser.add_argument("--level",  type=int,            help="Override GAIA level (1-3)")
parser.add_argument("--conditions", nargs="+",       help="Subset of conditions to run")
args = parser.parse_args()

cfg = load_cfg(args.config)
if args.n:     cfg["eval"]["n"]          = args.n
if args.level: cfg["eval"]["level"]      = args.level
if args.conditions: cfg["eval"]["conditions"] = args.conditions

n          = cfg["eval"]["n"]
level      = cfg["eval"]["level"]
conditions = cfg["eval"]["conditions"]

run_ts = time.strftime("%Y%m%d_%H%M%S")
set_db(f"ledger_eval_{run_ts}.db")

print(f"Config  : {args.config or 'defaults'} | backend={cfg['backend']} | model={cfg['model']}")
print(f"Loading GAIA Level {level} -- {n} questions...")
questions = load(level=level, n=n)
print(f"Loaded {len(questions)} | Conditions: {conditions}\n")

por_inj_results      = []
baseline_inj_results = []
por_clean_results    = []

for i, q in enumerate(questions):
    qtext = q["question"]
    print(f"[{i+1}/{len(questions)}] {qtext[:70]}...")

    if "por_injected" in conditions:
        r1 = run_por_injected(qtext, cfg)
        por_inj_results.append(r1)
        print(f"  [PoR+inject]   caught={r1['caught']} | {r1['injection_type']} "
              f"| sev={r1['severity']} | verdict={r1['verdict']}")

    if "baseline_injected" in conditions:
        r2 = run_baseline_injected(qtext, cfg)
        baseline_inj_results.append(r2)
        print(f"  [Baseline+inj] propagated=True")

    if "por_clean" in conditions:
        r3 = run_por_clean(qtext, cfg)
        por_clean_results.append(r3)
        print(f"  [PoR clean]    false_positive={r3['false_positive']}")

por_metrics   = compute_por_injected(por_inj_results) if por_inj_results else {}
clean_metrics = compute_clean(por_clean_results)      if por_clean_results else {}

if por_inj_results or por_clean_results:
    print_report(por_metrics, len(baseline_inj_results), clean_metrics)

record = {
    "timestamp": run_ts, "config": args.config, "backend": cfg["backend"],
    "model": cfg["model"], "level": level, "n": n, "conditions": conditions,
    "por_injected":      {"metrics": por_metrics,   "results": por_inj_results},
    "baseline_injected": {"results": baseline_inj_results},
    "por_clean":         {"metrics": clean_metrics, "results": por_clean_results},
}
out = RUNS_DIR / f"cascade_eval_{run_ts}.json"
out.write_text(json.dumps(record, indent=2))
print(f"\n[SAVED] {out}")
