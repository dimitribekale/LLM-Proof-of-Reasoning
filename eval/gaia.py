import os
from datasets import load_dataset

def load(level=1, n=None, split="validation"):
    token = os.getenv("HF_TOKEN")
    ds    = load_dataset("gaia-benchmark/GAIA", "2023_all", split=split, token=token)
    items = [x for x in ds if x["Level"] == str(level) and not x.get("file_name")]
    if n:
        items = items[:n]
    return [{"question": x["Question"], "answer": x["Final answer"], "level": x["Level"]}
            for x in items]
