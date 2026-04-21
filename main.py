from dotenv import load_dotenv
load_dotenv()

import json, time, networkx as nx
from pathlib import Path
from core.commit import gen_keypair
from core.ledger import init, build_dag, all_txns
from agents.planner import Planner
from agents.executor import Executor
from agents.critic import Critic

RUNS_DIR = Path("runs")
RUNS_DIR.mkdir(exist_ok=True)

def run(task):
    init()
    run_ts = time.strftime("%Y%m%d_%H%M%S")

    planner  = Planner("planner",  *gen_keypair())
    executor = Executor("executor", *gen_keypair())
    critic   = Critic("critic",    *gen_keypair())

    print(f"\n[TASK] {task}\n")

    plan   = planner.plan(task)
    print(f"[PLANNER]\n{plan['output']}\n")

    result = executor.execute(plan["output"], prev_ids=[plan["step_id"]])
    print(f"[EXECUTOR]\n{result['output']}\n")

    review = critic.critique(result["output"], prev_ids=[result["step_id"]])
    print(f"[CRITIC]\n{review['output']}\n")

    dag     = build_dag()
    acyclic = not any(True for _ in nx.simple_cycles(dag))
    print(f"[LEDGER] {dag.number_of_nodes()} nodes | {dag.number_of_edges()} edges | acyclic={acyclic}")

    txns = all_txns()
    record = {
        "task":      task,
        "timestamp": run_ts,
        "steps": {
            "planner":  {"output": plan["output"],   "step_id": plan["step_id"],   "commitment": plan["commitment"]},
            "executor": {"output": result["output"], "step_id": result["step_id"], "commitment": result["commitment"]},
            "critic":   {"output": review["output"], "step_id": review["step_id"], "commitment": review["commitment"]},
        },
        "ledger": {"nodes": dag.number_of_nodes(), "edges": dag.number_of_edges(), "acyclic": acyclic},
        "txns": txns,
    }

    out_path = RUNS_DIR / f"run_{run_ts}.json"
    out_path.write_text(json.dumps(record, indent=2))
    print(f"\n[SAVED] {out_path}")

    return record

if __name__ == "__main__":
    record = run("Summarize the key challenges of deploying LLMs in production.")
    print(f"\n[AUDIT] {len(record['txns'])} committed transactions")
    for t in record["txns"]:
        print(f"  {t['agent_id']:10s} | {t['step_id'][:8]}... | {t['commitment'][:20]}...")
