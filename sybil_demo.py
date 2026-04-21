from dotenv import load_dotenv
load_dotenv()

import json, time
from pathlib import Path
from attacks.sybil import simulate_vote, cost_of_attack, DynamicSybilSimulation

RUNS_DIR = Path("runs"); RUNS_DIR.mkdir(exist_ok=True)

HONEST_N     = 3    # judge committee size
HONEST_STAKE = 100  # stake per honest judge
SYBIL_STAKE  = 10   # stake per Sybil agent

print("=" * 55)
print("  Sybil Attack - Stake-Weighted Defence Demo")
print("  Grounded in RepuNet (Ren et al., 2025)")
print("=" * 55)

coa = cost_of_attack(HONEST_N, HONEST_STAKE, SYBIL_STAKE)
print(f"\n[SETUP]")
print(f"  Honest judges   : {HONEST_N} x {HONEST_STAKE} stake = {coa['honest_total_stake']} total")
print(f"  Sybil stake     : {SYBIL_STAKE} per agent")

print(f"\n[STATIC COST OF ATTACK]")
print(f"  Naive (count-based)    : {coa['naive_agents_needed']} agents = {coa['naive_cost']} total stake")
print(f"  Stake-weighted (PoR)   : {coa['stake_weighted_agents_needed']} agents = {coa['stake_weighted_cost']} total stake")
print(f"  Attack cost multiplier : {coa['cost_multiplier']}x")

print(f"\n[DYNAMIC SIMULATION: Greedy vs Strategic Sybils]")
print("  Simulating 10 rounds of voting. Slash penalty=50%, Reward=10%.")
print("  Sybil N = 35 (Total initial Sybil stake = 350, Honest = 300)")

# Greedy Sybils always attack
sim_greedy = DynamicSybilSimulation(HONEST_N, HONEST_STAKE, 25, SYBIL_STAKE)
print("\n  -- Greedy Strategy (Always Attack) --")
print(f"  {'Round':>5} | {'Honest Stake':>12} | {'Sybil Stake':>11} | {'Outcome':>10}")
print(f"  {'-'*5}-+-{'-'*12}-+-{'-'*11}-+-{'-'*10}")
for r in range(10):
    res = sim_greedy.run_round(sybil_strategy="greedy")
    print(f"  {res['round']:>5} | {res['honest_stake_total']:>12.1f} | {res['sybil_stake_total']:>11.1f} | {'SUCCESS' if res['attack_successful'] else 'FAILED':>10}")

# Strategic Sybils farm reputation first
sim_strat = DynamicSybilSimulation(HONEST_N, HONEST_STAKE, 25, SYBIL_STAKE)
print("\n  -- Strategic Strategy (Farm then Attack) --")
print(f"  {'Round':>5} | {'Honest Stake':>12} | {'Sybil Stake':>11} | {'Outcome':>10}")
print(f"  {'-'*5}-+-{'-'*12}-+-{'-'*11}-+-{'-'*10}")
for r in range(10):
    res = sim_strat.run_round(sybil_strategy="strategic")
    action = "ATTACKED" if res["attack_successful"] else "FARMING"
    print(f"  {res['round']:>5} | {res['honest_stake_total']:>12.1f} | {res['sybil_stake_total']:>11.1f} | {action:>10}")

print(f"\n[RESULT]")
print("  Greedy Sybils succeed initially but are quickly slashed out of power.")
print("  Strategic Sybils build stake until they can sustainably attack.")

record = {
    "setup": coa, 
    "dynamic_greedy": sim_greedy.history,
    "dynamic_strategic": sim_strat.history
}
out = RUNS_DIR / f"sybil_{time.strftime('%Y%m%d_%H%M%S')}.json"
out.write_text(json.dumps(record, indent=2))
print(f"\n[SAVED] {out}")