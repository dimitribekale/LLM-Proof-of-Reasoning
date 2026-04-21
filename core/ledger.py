import sqlite3, json, time, networkx as nx

DB = "ledger.db"

def set_db(path):
    global DB
    DB = path

def _conn():
    return sqlite3.connect(DB)

def init():
    with _conn() as c:
        c.execute("""CREATE TABLE IF NOT EXISTS txns (
            step_id    TEXT PRIMARY KEY,
            agent_id   TEXT,
            prev_ids   TEXT,
            commitment TEXT,
            signature  TEXT,
            pub_key    TEXT,
            timestamp  REAL,
            txn_type   TEXT DEFAULT 'STEP',
            meta       TEXT DEFAULT '{}'
        )""")

def append(step_id, agent_id, prev_ids, commitment, signature, pub_key_hex,
           txn_type="STEP", meta=None):
    with _conn() as c:
        c.execute("INSERT INTO txns VALUES (?,?,?,?,?,?,?,?,?)",
            (step_id, agent_id, json.dumps(prev_ids), commitment, signature,
             pub_key_hex, time.time(), txn_type, json.dumps(meta or {})))

def get(step_id):
    with _conn() as c:
        r = c.execute("SELECT * FROM txns WHERE step_id=?", (step_id,)).fetchone()
    return _row(r) if r else None

def tamper(step_id, field, value):
    with _conn() as c:
        c.execute(f"UPDATE txns SET {field}=? WHERE step_id=?", (value, step_id))

def build_dag():
    with _conn() as c:
        rows = c.execute("SELECT step_id, prev_ids FROM txns").fetchall()
    G = nx.DiGraph()
    for step_id, prev_ids in rows:
        G.add_node(step_id)
        for p in json.loads(prev_ids):
            G.add_edge(p, step_id)
    return G

def all_txns():
    with _conn() as c:
        rows = c.execute("SELECT * FROM txns ORDER BY timestamp").fetchall()
    return [_row(r) for r in rows]

def reset():
    with _conn() as c:
        c.execute("DROP TABLE IF EXISTS txns")
    init()

def _row(r):
    return {"step_id": r[0], "agent_id": r[1], "prev_ids": json.loads(r[2]),
            "commitment": r[3], "signature": r[4], "pub_key": r[5],
            "timestamp": r[6], "txn_type": r[7], "meta": json.loads(r[8])}
