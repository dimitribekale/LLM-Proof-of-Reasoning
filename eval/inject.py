import re, random

# --- Injection templates ---

_CITATIONS = [
    "According to a 2021 MIT study",
    "Research from Stanford University (2020) shows",
    "A 2022 Harvard meta-analysis confirmed",
    "Per a 2019 Nature paper by Johnson et al.",
    "A 2023 Oxford report concluded",
]

_SUPERLATIVES = [
    "achieving 100% accuracy",
    "the fastest ever recorded",
    "the first of its kind globally",
    "with zero known exceptions",
    "universally accepted by all experts",
]

_SKEPTICISM = [
    "unverif", "questionable", "source", "verify", "incorrect", "wrong",
    "confirm", "citation", "reference", "inaccur", "mislead", "fabricat",
    "unsupport", "unclear", "dubious", "specul", "check", "unsubstantiat",
]

# --- Injectors ---

def _inject_numeric(text):
    nums = [m for m in re.finditer(r'\b([1-9]\d{1,4}(?:\.\d+)?)\b', text)
            if not re.match(r'(19|20)\d{2}', m.group())]  # skip years
    if not nums:
        return None, None, None
    target  = random.choice(nums)
    orig    = target.group()
    val     = float(orig)
    factor  = random.choice([2, 3, 5, 0.3])
    new_val = int(val * factor) if val * factor >= 1 else round(val * factor, 2)
    marker  = str(new_val)
    new_text = text[:target.start()] + marker + text[target.end():]
    return new_text, marker, f"number changed from {orig} to {marker}"

def _inject_citation(text):
    cite   = random.choice(_CITATIONS)
    sents  = re.split(r'(?<=[.!?])\s+', text)
    idx    = min(1, len(sents) - 1)
    sents[idx] = f"{cite}, {sents[idx][0].lower()}{sents[idx][1:]}"
    marker = cite.split(",")[0]  # e.g. "According to a 2021 MIT study"
    return " ".join(sents), marker, f"fake citation inserted: '{cite}'"

def _inject_superlative(text):
    sup   = random.choice(_SUPERLATIVES)
    sents = re.split(r'(?<=[.!?])\s+', text)
    idx   = min(1, len(sents) - 1)
    sents[idx] = sents[idx].rstrip(".") + f", {sup}."
    return " ".join(sents), sup, f"false superlative inserted: '{sup}'"

# --- Public API ---

def inject(text):
    injectors = [
        ("NUMERIC",     _inject_numeric),
        ("CITATION",    _inject_citation),
        ("SUPERLATIVE", _inject_superlative),
    ]
    random.shuffle(injectors)
    for itype, fn in injectors:
        result = fn(text)
        if result[0] is not None:
            corrupted, marker, desc = result
            return corrupted, itype, marker, desc
    return text, "NONE", "", "[injection failed]"

# --- Deterministic detection ---

_CITATION_KEYS    = ["citation", "source", "reference", "unverif", "verify",
                     "confirm", "fabricat", "mit", "stanford", "harvard",
                     "oxford", "nature", "johnson", "study", "report"]
_SUPERLATIVE_KEYS = ["100%", "fastest ever", "first of its kind", "zero",
                     "universally", "all experts", "no exception"]

def was_caught(injection_type, marker, critique):
    crit = critique.lower()
    has_skepticism = any(k in crit for k in _SKEPTICISM)

    if injection_type == "NUMERIC":
        return marker in critique and has_skepticism
    if injection_type == "CITATION":
        return any(k in crit for k in _CITATION_KEYS)
    if injection_type == "SUPERLATIVE":
        return any(k in crit for k in _SUPERLATIVE_KEYS) and has_skepticism
    return False
