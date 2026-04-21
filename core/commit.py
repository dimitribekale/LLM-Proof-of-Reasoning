import hashlib, json
from cryptography.hazmat.primitives.asymmetric import ec
from cryptography.hazmat.primitives import hashes

def hash_step(agent_id, prev_ids, prompt, tools, cot, output):
    data = json.dumps({
        "agent_id": agent_id,
        "prev_ids": sorted(prev_ids),
        "prompt": prompt,
        "tools": tools,
        "cot": cot,
        "output": output,
    }, sort_keys=True)
    return hashlib.sha256(data.encode()).hexdigest()

def gen_keypair():
    key = ec.generate_private_key(ec.SECP256K1())
    return key, key.public_key()

def sign(private_key, commitment):
    return private_key.sign(commitment.encode(), ec.ECDSA(hashes.SHA256())).hex()

def verify(public_key, commitment, sig_hex):
    try:
        public_key.verify(bytes.fromhex(sig_hex), commitment.encode(), ec.ECDSA(hashes.SHA256()))
        return True
    except Exception:
        return False
