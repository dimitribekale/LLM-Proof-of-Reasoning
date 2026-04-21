from collections import defaultdict

def compute_por_injected(results):
    n   = len(results)
    if not n:
        return {}

    caught        = sum(r["caught"] for r in results)
    caught_det    = sum(r["caught_det"] for r in results)
    caught_formal = sum(r["formal_catch"] for r in results)
    challenged    = sum(r["challenged"] for r in results)
    upheld        = sum(r.get("verdict") == "UPHELD" for r in results)

    by_type = defaultdict(lambda: {"n": 0, "caught": 0})
    for r in results:
        t = r["injection_type"]
        by_type[t]["n"]      += 1
        by_type[t]["caught"] += int(r["caught"])

    return {
        "n": n,
        "catch_rate":       round(caught / n, 3),
        "catch_det":        round(caught_det / n, 3),
        "catch_formal":     round(caught_formal / n, 3),
        "propagation_rate": round(1 - caught / n, 3),
        "challenge_rate":   round(challenged / n, 3),
        "upheld": upheld, "rejected": challenged - upheld,
        "by_type": {t: {"n": v["n"],
                        "catch_rate": round(v["caught"] / v["n"], 3)}
                    for t, v in by_type.items()},
    }

def compute_clean(results):
    n  = len(results)
    fp = sum(r["false_positive"] for r in results)
    return {"n": n, "false_positive_rate": round(fp / n, 3) if n else 0}

def print_report(por_inj, baseline_n, por_clean):
    print("\n" + "=" * 52)
    print("  CASCADING ERROR EVALUATION — RESULTS")
    print("=" * 52)

    print(f"\n[PoR + Injected Hallucination]  n={por_inj['n']}")
    print(f"  Catch rate (total)      : {por_inj['catch_rate']*100:.1f}%")
    print(f"    via critic detection  : {por_inj['catch_det']*100:.1f}%")
    print(f"    via formal verdict    : {por_inj['catch_formal']*100:.1f}%")
    print(f"  Propagation rate        : {por_inj['propagation_rate']*100:.1f}%")
    print(f"  Challenge rate          : {por_inj['challenge_rate']*100:.1f}%")
    print(f"  Upheld / Rejected       : {por_inj['upheld']} / {por_inj['rejected']}")
    print(f"  By injection type:")
    for t, v in por_inj["by_type"].items():
        print(f"    {t:12s}: {v['catch_rate']*100:.0f}%  (n={v['n']})")

    print(f"\n[Baseline + Injected]           n={baseline_n}")
    print(f"  Catch rate              : 0.0%  (no mechanism)")
    print(f"  Propagation rate        : 100.0%")

    print(f"\n[PoR Clean — False Positive]    n={por_clean['n']}")
    print(f"  False positive rate     : {por_clean['false_positive_rate']*100:.1f}%")

    reduction = (1 - por_inj["propagation_rate"]) * 100
    print(f"\n  >> Cascading error reduction vs baseline: {reduction:.1f}%")
