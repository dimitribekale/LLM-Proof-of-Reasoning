import uuid, os
from anthropic import Anthropic
from openai import OpenAI
from cryptography.hazmat.primitives.serialization import Encoding, PublicFormat
from core.commit import hash_step, sign
from core.ledger import append

_anthropic_client = None
_ollama_client    = None

def _get_anthropic():
    global _anthropic_client
    if _anthropic_client is None:
        _anthropic_client = Anthropic(api_key=os.getenv("ANTHROPIC_API_KEY"))
    return _anthropic_client

def _get_ollama(base_url="http://localhost:11434/v1"):
    global _ollama_client
    if _ollama_client is None:
        _ollama_client = OpenAI(base_url=base_url, api_key="ollama")
    return _ollama_client

DEFAULT_MODEL   = "claude-haiku-4-5-20251001"
DEFAULT_BACKEND = "anthropic"

class PoRAgent:
    def __init__(self, agent_id, private_key, public_key,
                 model=DEFAULT_MODEL, max_tokens=512,
                 backend=DEFAULT_BACKEND, base_url="http://localhost:11434/v1"):
        self.agent_id     = agent_id
        self.private_key  = private_key
        self.public_key   = public_key
        self.pub_key_hex  = public_key.public_bytes(Encoding.PEM, PublicFormat.SubjectPublicKeyInfo).hex()
        self.model        = model
        self.max_tokens   = max_tokens
        self.backend      = backend
        self.base_url     = base_url
        self.last_step_id = None

    def _call(self, prompt):
        if self.backend == "ollama":
            resp = _get_ollama(self.base_url).chat.completions.create(
                model=self.model, max_tokens=self.max_tokens,
                messages=[{"role": "user", "content": prompt}]
            )
            return resp.choices[0].message.content
        else:
            resp = _get_anthropic().messages.create(
                model=self.model, max_tokens=self.max_tokens,
                messages=[{"role": "user", "content": prompt}]
            )
            return resp.content[0].text

    def step(self, prompt, tools_called=None, prev_ids=None):
        prev_ids     = prev_ids or ([self.last_step_id] if self.last_step_id else [])
        tools_called = tools_called or []

        output     = self._call(prompt)
        step_id    = str(uuid.uuid4())
        commitment = hash_step(self.agent_id, prev_ids, prompt, tools_called, "", output)
        sig        = sign(self.private_key, commitment)
        append(step_id, self.agent_id, prev_ids, commitment, sig, self.pub_key_hex)

        self.last_step_id = step_id
        return {"step_id": step_id, "output": output, "commitment": commitment}
