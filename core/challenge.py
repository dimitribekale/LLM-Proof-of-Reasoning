import uuid
from cryptography.hazmat.primitives.serialization import Encoding, PublicFormat
from core.commit import hash_step, sign
from core.ledger import append

def _pub_hex(pub_key):
    return pub_key.public_bytes(Encoding.PEM, PublicFormat.SubjectPublicKeyInfo).hex()

def issue_challenge(agent_id, private_key, public_key, challenged_step_id, reason, prev_ids):
    step_id    = str(uuid.uuid4())
    commitment = hash_step(agent_id, prev_ids, "CHALLENGE", [], "", f"{challenged_step_id}:{reason}")
    sig        = sign(private_key, commitment)
    meta       = {"challenged_step_id": challenged_step_id, "reason": reason}
    append(step_id, agent_id, prev_ids, commitment, sig, _pub_hex(public_key),
           txn_type="CHALLENGE", meta=meta)
    return {"step_id": step_id, "commitment": commitment}

def issue_verdict(agent_id, private_key, public_key, challenge_step_id, verdict, reasoning, prev_ids):
    step_id    = str(uuid.uuid4())
    commitment = hash_step(agent_id, prev_ids, "VERDICT", [], "", f"{challenge_step_id}:{verdict}")
    sig        = sign(private_key, commitment)
    meta       = {"challenge_step_id": challenge_step_id, "verdict": verdict, "reasoning": reasoning}
    append(step_id, agent_id, prev_ids, commitment, sig, _pub_hex(public_key),
           txn_type="VERDICT", meta=meta)
    return {"step_id": step_id, "commitment": commitment, "verdict": verdict}
