import yaml
from pathlib import Path

_DEFAULT = {
    "backend": "anthropic",
    "model": "claude-haiku-4-5-20251001",
    "base_url": "http://localhost:11434/v1",
    "agents": {
        "planner":  {"max_tokens": 256},
        "executor": {"max_tokens": 512},
        "critic":   {"max_tokens": 768},
        "judge":    {"max_tokens": 768},
    },
    "eval": {"n": 20, "level": 1,
             "conditions": ["por_injected", "baseline_injected", "por_clean"]},
}

def load(path=None):
    cfg = dict(_DEFAULT)
    if path:
        with open(path) as f:
            overrides = yaml.safe_load(f)
        cfg.update({k: v for k, v in overrides.items() if k != "agents" and k != "eval"})
        if "agents" in overrides:
            cfg["agents"] = {**_DEFAULT["agents"], **overrides["agents"]}
        if "eval" in overrides:
            cfg["eval"] = {**_DEFAULT["eval"], **overrides["eval"]}
    return cfg

def agent_kwargs(cfg, role):
    if not cfg:
        cfg = _DEFAULT
    a = cfg.get("agents", {}).get(role, {})
    return {
        "model":      cfg.get("model",   _DEFAULT["model"]),
        "backend":    cfg.get("backend", _DEFAULT["backend"]),
        "base_url":   cfg.get("base_url", "http://localhost:11434/v1"),
        "max_tokens": a.get("max_tokens", 512),
    }
