from core.agent import PoRAgent

_SYS = "You are a task planner. Break the given task into clear numbered subtasks. Be concise."

class Planner(PoRAgent):
    def plan(self, task, prev_ids=None):
        return self.step(f"{_SYS}\n\nTask: {task}", prev_ids=prev_ids)
