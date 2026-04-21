from dotenv import load_dotenv
load_dotenv()

import json, time, os
from pathlib import Path
from anthropic import Anthropic

RUNS_DIR = Path("runs")
RUNS_DIR.mkdir(exist_ok=True)

client = Anthropic(api_key=os.getenv("ANTHROPIC_API_KEY"))
MODEL  = "claude-haiku-4-5-20251001"

_PLANNER_SYS  = "You are a task planner. Break the given task into clear numbered subtasks. Be concise."
_EXECUTOR_SYS = "You are an executor. Complete the assigned subtask and return a clear result."
_CRITIC_SYS   = "You are a critic. Review the output for correctness and hallucinations. Flag issues clearly."

def call(system, user, max_tokens=512):
    msg = client.messages.create(
        model=MODEL, max_tokens=max_tokens,
        messages=[{"role": "user", "content": f"{system}\n\n{user}"}]
    )
    return msg.content[0].text

TASK = "List the top 3 benefits of quantum computing with statistics."

print("=" * 55)
print("  BASELINE — No PoR (mutable, unverified chain)")
print("=" * 55)
print(f"\n[TASK] {TASK}\n")

run_ts = time.strftime("%Y%m%d_%H%M%S")

plan   = call(_PLANNER_SYS,  f"Task: {TASK}")
print(f"[PLANNER]\n{plan}\n")

result = call(_EXECUTOR_SYS, f"Subtask: {plan}")
print(f"[EXECUTOR]\n{result}\n")

review = call(_CRITIC_SYS,   f"Output:\n{result}", max_tokens=1024)
print(f"[CRITIC]\n{review}\n")

print("[LEDGER] None — outputs are mutable, unsigned, unverifiable")
print("[AUDIT]  No tamper-proof record exists. History can be rewritten silently.")

record = {
    "task": TASK, "timestamp": run_ts, "type": "baseline",
    "steps": {"planner": plan, "executor": result, "critic": review},
    "ledger": None,
}

out_path = RUNS_DIR / f"baseline_{run_ts}.json"
out_path.write_text(json.dumps(record, indent=2))
print(f"\n[SAVED] {out_path}")
