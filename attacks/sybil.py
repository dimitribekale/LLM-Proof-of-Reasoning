import math
import random

def weighted_vote(votes):
    """votes: list of {verdict: str, stake: int}"""
    tally = {}
    for v in votes:
        tally[v["verdict"]] = tally.get(v["verdict"], 0) + v["stake"]
    return max(tally, key=tally.get) if tally else "REJECTED", tally

def naive_vote(votes):
    tally = {}
    for v in votes:
        tally[v["verdict"]] = tally.get(v["verdict"], 0) + 1
    return max(tally, key=tally.get) if tally else "REJECTED", tally

def cost_of_attack(honest_n, honest_stake, sybil_stake, correct_verdict="UPHELD"):
    honest_total = honest_n * honest_stake
    naive_needed = honest_n + 1
    naive_cost   = naive_needed * sybil_stake

    sw_needed = math.floor(honest_total / sybil_stake) + 1
    sw_cost   = sw_needed * sybil_stake

    return {
        "honest_total_stake": honest_total,
        "sybil_stake_per_agent": sybil_stake,
        "naive_agents_needed": naive_needed,
        "naive_cost": naive_cost,
        "stake_weighted_agents_needed": sw_needed,
        "stake_weighted_cost": sw_cost,
        "cost_multiplier": round(sw_cost / naive_cost, 1),
    }

def simulate_vote(honest_n, honest_stake, sybil_n, sybil_stake, correct_verdict="UPHELD"):
    """Legacy single-round simulation for backward compatibility."""
    wrong = "REJECTED" if correct_verdict == "UPHELD" else "UPHELD"
    votes = ([{"verdict": correct_verdict, "stake": honest_stake}] * honest_n +
             [{"verdict": wrong,           "stake": sybil_stake}]  * sybil_n)

    sw_verdict, sw_tally = weighted_vote(votes)
    nv_verdict, nv_tally = naive_vote(votes)

    return {
        "sybil_n": sybil_n,
        "stake_weighted": {"verdict": sw_verdict, "tally": sw_tally, "correct": sw_verdict == correct_verdict},
        "naive":          {"verdict": nv_verdict, "tally": nv_tally, "correct": nv_verdict == correct_verdict},
    }

class DynamicSybilSimulation:
    """
    Conference-Ready Implementation: Game-theoretic multi-round Sybil attack model
    incorporating reputation decay, strategic voting, and stake slashing.
    """
    def __init__(self, honest_n, initial_honest_stake, sybil_n, initial_sybil_stake):
        self.honest_agents = [{"id": f"h_{i}", "stake": initial_honest_stake} for i in range(honest_n)]
        self.sybil_agents  = [{"id": f"s_{i}", "stake": initial_sybil_stake} for i in range(sybil_n)]
        self.history = []

    def get_total_stakes(self):
        h_stake = sum(a["stake"] for a in self.honest_agents)
        s_stake = sum(a["stake"] for a in self.sybil_agents)
        return h_stake, s_stake

    def run_round(self, correct_verdict="UPHELD", sybil_strategy="greedy", slash_penalty=0.5, reward_bonus=0.1):
        h_stake, s_stake = self.get_total_stakes()
        wrong_verdict = "REJECTED" if correct_verdict == "UPHELD" else "UPHELD"

        votes = []
        # Honest agents always vote correctly
        for a in self.honest_agents:
            if a["stake"] > 0:
                votes.append({"id": a["id"], "verdict": correct_verdict, "stake": a["stake"], "is_sybil": False})

        # Sybil strategy
        for a in self.sybil_agents:
            if a["stake"] <= 0: continue
            vote_verdict = wrong_verdict
            if sybil_strategy == "strategic":
                # Only attack if Sybil stake > Honest stake, otherwise vote honestly to farm reputation
                if s_stake <= h_stake * 1.1: # Need 10% margin of safety
                    vote_verdict = correct_verdict
            votes.append({"id": a["id"], "verdict": vote_verdict, "stake": a["stake"], "is_sybil": True})

        # Calculate outcome
        final_verdict, tally = weighted_vote(votes)
        is_attack_success = (final_verdict == wrong_verdict)

        # Apply slashing and rewards based on PoR consensus (the winning verdict is taken as truth by the network)
        for v in votes:
            agent_list = self.sybil_agents if v["is_sybil"] else self.honest_agents
            agent = next(a for a in agent_list if a["id"] == v["id"])
            if v["verdict"] == final_verdict:
                # Rewarded for voting with consensus
                agent["stake"] += agent["stake"] * reward_bonus
            else:
                # Slashed for voting against consensus
                agent["stake"] -= agent["stake"] * slash_penalty

        self.history.append({
            "round": len(self.history) + 1,
            "honest_stake_total": h_stake,
            "sybil_stake_total": s_stake,
            "final_verdict": final_verdict,
            "attack_successful": is_attack_success,
            "tally": tally
        })

        return self.history[-1]