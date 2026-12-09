"""Estimate what a social-ops cycle will cost in OpenSEO credits, and refuse the bad ones.

Usage:
    python cost_gate.py plan.json            # check a cycle plan
    python cost_gate.py  --rates             # print the rate table
    python cost_gate.py  --log              # show recorded spend

plan.json:
    {"cycle": "2026-12-08 / bgproof week 1-4",
     "calls": [{"action": "get_keyword_metrics", "units": 15},
               {"action": "get_serp_results", "units": 2}]}

Exit codes: 0 within gates, 1 over a gate, 2 bad input.
"""
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
LOG = HERE.parent / "spend-log.json"

# Observed from real runs on this account (see the study logs). Units:
#   keyword_metrics -> keywords in one call
#   serp            -> keywords queried
#   research        -> seeds
#   overview        -> domains
#   profile         -> pages
RATES = {
    "get_keyword_metrics": {"per_unit": 0.7, "unit": "keyword", "free_tier": 0},
    "get_serp_results": {"per_unit": 100.0, "unit": "keyword", "free_tier": 0},
    "research_keywords": {"per_unit": 54.0, "unit": "seed", "free_tier": 0},
    "get_backlinks_overview": {"per_unit": 85.0, "unit": "domain", "free_tier": 0},
    "get_backlinks_profile": {"per_unit": 345.0, "unit": "page", "free_tier": 0},
}

FREE = {
    "list_saved_keywords", "get_project_context", "save_keywords", "whoami",
    "get_ai_visibility_tracker", "list_projects", "list_reports",
}

CYCLE_BUDGET = 40     # planned spend for one four-week cycle
CALL_GUARD = 30       # a single call above this needs approval first
HARD_CEILING = 100    # nothing in one cycle goes above this
NEEDS_APPROVAL = {"research_keywords", "get_backlinks_overview", "get_backlinks_profile"}


def price(action: str, units: int) -> float:
    if action in FREE:
        return 0.0
    rate = RATES.get(action)
    if rate is None:
        raise SystemExit(f"unknown action: {action} (add it to RATES first)")
    return rate["per_unit"] * units


def check(plan: dict) -> int:
    total = 0.0
    problems = []
    approvals = []
    print(f"cycle: {plan.get('cycle', '(unnamed)')}\n")
    print(f"{'action':28} {'units':>6} {'credits':>9}  note")
    for call in plan.get("calls", []):
        action = call["action"]
        units = int(call.get("units", 1))
        cost = price(action, units)
        note = ""
        if action in FREE:
            note = "free"
        elif action in NEEDS_APPROVAL:
            approvals.append(action)
            note = "needs approval"
        if cost > CALL_GUARD:
            problems.append(f"{action} alone is {cost:.0f} credits (per-call guard {CALL_GUARD})")
        total += cost
        print(f"{action:28} {units:>6} {cost:>9.1f}  {note}")

    print(f"\nprojected total: {total:.1f} credits")
    print(f"gates: cycle budget {CYCLE_BUDGET} | per call {CALL_GUARD} | hard ceiling {HARD_CEILING}")

    if total > CYCLE_BUDGET:
        problems.append(f"cycle total {total:.0f} exceeds the {CYCLE_BUDGET}-credit cycle budget")
    if total > HARD_CEILING:
        problems.append(f"cycle total {total:.0f} exceeds the {HARD_CEILING}-credit hard ceiling")
    if approvals:
        print(f"\napproval required before running: {', '.join(sorted(set(approvals)))}")

    if problems:
        print("\nBLOCKED")
        for p in problems:
            print(f"  - {p}")
        print("\nFree alternatives first: get_project_context, list_saved_keywords, last30days.")
        return 1

    print("\nOK to run, inside the gates.")
    return 0


def main() -> int:
    args = sys.argv[1:]
    if not args or args[0] in ("-h", "--help"):
        print(__doc__)
        return 2
    if args[0] == "--rates":
        for name, r in RATES.items():
            print(f"{name:28} {r['per_unit']:>6.1f} / {r['unit']}")
        return 0
    if args[0] == "--log":
        if not LOG.exists():
            print("no spend recorded yet")
            return 0
        for row in json.loads(LOG.read_text(encoding="utf-8")):
            print(f"{row['date']:10} {row['cycle'][:34]:34} {row['spent']:>6.1f} credits")
        return 0

    plan = json.loads(Path(args[0]).read_text(encoding="utf-8-sig"))
    return check(plan)


if __name__ == "__main__":
    sys.exit(main())
