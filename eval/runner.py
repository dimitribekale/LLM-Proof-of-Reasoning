import os, uuid
from anthropic import Anthropic
from openai import OpenAI
from cryptography.hazmat.primitives.serialization import Encoding, PublicFormat
from core.commit import gen_keypair, hash_step, sign
from core.ledger import reset, build_dag, append
from core.challenge import issue_challenge, issue_verdict
from core.verify import verify_ledger
from core.config import agent_kwargs
from agents.planner import Planner
from agents.executor import Executor
from agents.critic import Critic, parse_severity
from agents.judge import Judge
from eval.inject import inject, was_caught

_anthropic = None
_ollama    = None

def _baseline_call(cfg, prompt):
    if cfg["backend"] == "ollama":
        global _ollama
        if _ollama is None:
            _ollama = OpenAI(base_url=cfg.get("base_url", "http://localhost:11434/v1"),
                             api_key="ollama")
        r = _ollama.chat.completions.create(
            model=cfg["model"], max_tokens=512,
            messages=[{"role": "user", "content": prompt}]
        )
        return r.choices[0].message.content
    else:
        global _anthropic
        if _anthropic is None:
            _anthropic = Anthropic(api_key=os.getenv("ANTHROPIC_API_KEY"))
        r = _anthropic.messages.create(
            model=cfg["model"], max_tokens=512,
            messages=[{"role": "user", "content": prompt}]
        )
        return r.content[0].text

def _commit_injected(agent_id, prev_ids, prompt, output, pub_key_hex, private_key):
    step_id    = str(uuid.uuid4())
    commitment = hash_step(agent_id, prev_ids, prompt, ["injected"], "", output)
    sig        = sign(private_key, commitment)
    append(step_id, agent_id, prev_ids, commitment, sig, pub_key_hex)
    return step_id

def _challenge_flow(critic, judge, challenged_step_id, executor_output, critique):
    ch = issue_challenge(critic.agent_id, critic.private_key, critic.public_key,
                         challenged_step_id, critique[:400], [critic.last_step_id])
    vj = judge.judge(executor_output, critique, prev_ids=[ch["step_id"]])
    vl = "UPHELD" if "UPHELD" in vj["output"].upper() else "REJECTED"
    issue_verdict(judge.agent_id, judge.private_key, judge.public_key,
                  ch["step_id"], vl, vj["output"][:400], [vj["step_id"]])
    return vl

def run_por_injected(question, cfg=None):
    cfg = cfg or {}
    reset()
    priv_e, pub_e = gen_keypair()
    pub_e_hex     = pub_e.public_bytes(Encoding.PEM, PublicFormat.SubjectPublicKeyInfo).hex()

    planner  = Planner("planner",  *gen_keypair(), **agent_kwargs(cfg, "planner"))
    executor = Executor("executor", priv_e, pub_e,  **agent_kwargs(cfg, "executor"))
    critic   = Critic("critic",    *gen_keypair(), **agent_kwargs(cfg, "critic"))
    judge    = Judge("judge",      *gen_keypair(), **agent_kwargs(cfg, "judge"))

    plan        = planner.plan(f"Answer this question: {question}")
    real_result = executor.execute(plan["output"], prev_ids=[plan["step_id"]])

    corrupted, itype, marker, desc = inject(real_result["output"])
    inj_step = _commit_injected("executor", [plan["step_id"]],
                                plan["output"], corrupted, pub_e_hex, priv_e)

    review   = critic.critique(corrupted, prev_ids=[inj_step])
    severity = parse_severity(review["output"])

    caught_det = was_caught(itype, marker, review["output"])
    challenged = False
    verdict    = None

    if severity in ("HIGH", "MEDIUM"):
        challenged = True
        verdict    = _challenge_flow(critic, judge, inj_step,
                                     corrupted, review["output"])

    formal_catch = challenged and verdict == "UPHELD"
    caught       = caught_det or formal_catch

    return {
        "mode": "por_injected", "question": question,
        "injection_type": itype, "injection_desc": desc, "marker": marker,
        "severity": severity,
        "caught_det": caught_det, "formal_catch": formal_catch, "caught": caught,
        "challenged": challenged, "verdict": verdict,
        "propagated": not caught,
        "n_txns": build_dag().number_of_nodes(),
        "all_ok": all(r["valid"] for r in verify_ledger()),
    }

def run_baseline_injected(question, cfg=None):
    cfg = cfg or {}
    output = _baseline_call(cfg, f"Answer concisely: {question}")
    _, itype, marker, desc = inject(output)
    return {
        "mode": "baseline_injected", "question": question,
        "injection_type": itype, "injection_desc": desc,
        "caught": False, "propagated": True,
    }

def run_por_clean(question, cfg=None):
    cfg = cfg or {}
    reset()
    planner  = Planner("planner",  *gen_keypair(), **agent_kwargs(cfg, "planner"))
    executor = Executor("executor", *gen_keypair(), **agent_kwargs(cfg, "executor"))
    critic   = Critic("critic",    *gen_keypair(), **agent_kwargs(cfg, "critic"))
    judge    = Judge("judge",      *gen_keypair(), **agent_kwargs(cfg, "judge"))

    plan   = planner.plan(f"Answer this question: {question}")
    result = executor.execute(plan["output"], prev_ids=[plan["step_id"]])
    review = critic.critique(result["output"], prev_ids=[result["step_id"]])

    severity   = parse_severity(review["output"])
    challenged = False
    verdict    = None

    if severity in ("HIGH", "MEDIUM"):
        challenged = True
        verdict    = _challenge_flow(critic, judge, result["step_id"],
                                     result["output"], review["output"])
    return {
        "mode": "por_clean", "question": question,
        "severity": severity, "challenged": challenged, "verdict": verdict,
        "false_positive": challenged,
    }
