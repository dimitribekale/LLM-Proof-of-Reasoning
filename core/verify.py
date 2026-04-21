from cryptography.hazmat.primitives.serialization import load_pem_public_key
from core.commit import verify
from core.ledger import all_txns

def verify_ledger():
    txns    = all_txns()
    results = []
    for t in txns:
        pub_key = load_pem_public_key(bytes.fromhex(t["pub_key"]))
        valid   = verify(pub_key, t["commitment"], t["signature"])
        results.append({"step_id": t["step_id"], "agent_id": t["agent_id"], "valid": valid})
    return results

def print_report(results):
    all_ok = all(r["valid"] for r in results)
    print(f"\n[VERIFY] {'ALL OK' if all_ok else 'TAMPERING DETECTED'}")
    for r in results:
        status = "OK" if r["valid"] else "FAIL"
        print(f"  [{status}] {r['agent_id']:10s} | {r['step_id'][:8]}...")
    return all_ok
