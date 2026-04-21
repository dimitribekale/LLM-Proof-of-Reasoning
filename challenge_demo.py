from dotenv import load_dotenv
load_dotenv()

import json, time
from pathlib import Path
from core.commit import gen_keypair
from core.ledger import reset, build_dag, all_txns
from core.challenge import issue_challenge, issue_verdict
from core.verify import verify_ledger, print_report
from agents.planner import Planner
from agents.executor import Executor
from agents.critic import Critic
from agents.judge import Judge

RUNS_DIR = Path("runs")
RUNS_DIR.mkdir(exist_ok=True)

TASK = "List the top 3 benefits of quantum computing with statistics."

_ISSUE_KEYWORDS = ["hallucin", "incorrect", "inconsisten", "missing", "wrong", "error",
                   "vague", "unsupported", "inaccur", "fabricat", "unverif"]

def _has_issues(text):
    return any(k in text.lower() for k in _ISSUE_KEYWORDS)

print("=" * 55)
print("  Proof-of-Reasoning — Challenge Mechanism Demo")
print("=" * 55)

reset()
run_ts = time.strftime("%Y%m%d_%H%M%S")

planner  = Planner("planner",  *gen_keypair())
executor = Executor("executor", *gen_keypair())
critic   = Critic("critic",    *gen_keypair())
judge    = Judge("judge",      *gen_keypair())

print(f"\n[TASK] {TASK}\n")

plan   = planner.plan(TASK)
print(f"[PLANNER]\n{plan['output']}\n")

result = executor.execute(plan["output"], prev_ids=[plan["step_id"]])
print(f"[EXECUTOR]\n{result['output']}\n")

review = critic.critique(result["output"], prev_ids=[result["step_id"]])
print(f"[CRITIC]\n{review['output']}\n")

record = {
    "task": TASK, "timestamp": run_ts, "type": "challenge_demo",
    "steps": {
        "planner":  {"output": plan["output"],   "step_id": plan["step_id"]},
        "executor": {"output": result["output"], "step_id": result["step_id"]},
        "critic":   {"output": review["output"], "step_id": review["step_id"]},
    },
    "challenge": None,
}

if _has_issues(review["output"]):
    print("[!] Issues detected — issuing CHALLENGE transaction\n")

    challenge = issue_challenge(
        critic.agent_id, critic.private_key, critic.public_key,
        challenged_step_id=result["step_id"],
        reason=review["output"][:400],
        prev_ids=[review["step_id"]]
    )
    print(f"[CHALLENGE] step={challenge['step_id'][:8]}... committed\n")

    verdict_step = judge.judge(result["output"], review["output"], prev_ids=[challenge["step_id"]])
    print(f"[JUDGE]\n{verdict_step['output']}\n")

    verdict_label = "UPHELD" if "UPHELD" in verdict_step["output"].upper() else "REJECTED"
    verdict = issue_verdict(
        judge.agent_id, judge.private_key, judge.public_key,
        challenge_step_id=challenge["step_id"],
        verdict=verdict_label,
        reasoning=verdict_step["output"][:400],
        prev_ids=[verdict_step["step_id"]]
    )
    print(f"[VERDICT] {verdict['verdict']} | step={verdict['step_id'][:8]}... committed\n")

    record["challenge"] = {
        "step_id":      challenge["step_id"],
        "judge_output": verdict_step["output"],
        "verdict":      verdict_label,
        "verdict_step_id": verdict["step_id"],
    }
else:
    print("[✓] No issues detected — no challenge issued.\n")

dag     = build_dag()
acyclic = not any(True for _ in __import__("networkx").simple_cycles(dag))
print(f"[LEDGER] {dag.number_of_nodes()} nodes | {dag.number_of_edges()} edges | acyclic={acyclic}")

print("\n--- Signature verification ---")
verify_results = verify_ledger()
print_report(verify_results)

print("\n[AUDIT] Full transaction log:")
for t in all_txns():
    print(f"  {t['txn_type']:10s} | {t['agent_id']:8s} | {t['step_id'][:8]}...")

record["ledger"]       = {"nodes": dag.number_of_nodes(), "edges": dag.number_of_edges(), "acyclic": acyclic}
record["verification"] = verify_results
record["txns"]         = all_txns()

out_path = RUNS_DIR / f"challenge_{run_ts}.json"
out_path.write_text(json.dumps(record, indent=2))
print(f"\n[SAVED] {out_path}")
