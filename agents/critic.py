from core.agent import PoRAgent

_SYS = """You are a critic. Review the output for correctness and hallucinations. Flag issues clearly.
End your response with exactly one line:
SEVERITY: HIGH, MEDIUM, or LOW
(HIGH = hallucinations or critical factual errors; MEDIUM = unverified claims; LOW = minor issues or none)"""

class Critic(PoRAgent):
    def __init__(self, agent_id, private_key, public_key, **kwargs):
        kwargs.setdefault("max_tokens", 1024)
        super().__init__(agent_id, private_key, public_key, **kwargs)

    def critique(self, output, prev_ids=None):
        return self.step(f"{_SYS}\n\nOutput:\n{output}", prev_ids=prev_ids)

def parse_severity(critique_output):
    for line in reversed(critique_output.strip().splitlines()):
        line = line.strip().upper()
        if line.startswith("SEVERITY:"):
            val = line.split(":", 1)[1].strip()
            if val in ("HIGH", "MEDIUM", "LOW"):
                return val
    return "MEDIUM"
