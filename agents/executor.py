from core.agent import PoRAgent

_SYS = "You are an executor. Complete the assigned subtask and return a clear, concise result."

class Executor(PoRAgent):
    def __init__(self, agent_id, private_key, public_key, **kwargs):
        kwargs.setdefault("max_tokens", 1024)
        super().__init__(agent_id, private_key, public_key, **kwargs)

    def execute(self, subtask, prev_ids=None):
        return self.step(f"{_SYS}\n\nSubtask: {subtask}", prev_ids=prev_ids)
