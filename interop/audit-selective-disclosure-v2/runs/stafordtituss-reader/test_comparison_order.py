"""Checks the order of evaluation in context mode: the value comparison runs
only after link standing, the independence basis and both value standings
permit it. Synthetic, non-study input: edge/unrelated-file-added from
edge-cases/ (test seeds), whose evidence verifies and whose values match.
None of the three proposed context rows is run here.

    python3 -I test_comparison_order.py
"""
import copy
import importlib.util
import os
import sys

_here = os.path.dirname(os.path.abspath(__file__))
_spec = importlib.util.spec_from_file_location("sd_reader", os.path.join(_here, "reader.py"))
sd = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(sd)

ROOT = os.path.join(_here, "edge-cases")
CASE = os.path.join(ROOT, "cases", "edge", "unrelated-file-added")
KEYS = {r: sd.load_public_key(os.path.join(ROOT, "keys", r + ".pem")) for r in ("approver", "observer")}

BASE = {
    "kind": "relying_context",
    "standing": {"approver": {"approved_value": "accepted"},
                 "observer": {"link_assertion": "accepted", "observation": "accepted"}},
    "independence": {"required": False, "between": ["observer", "approver"],
                     "profile": "observer-approver-control-v1", "basis": None},
    "keys": {"approver": {}, "observer": {}},
}


def ctx(**change):
    c = copy.deepcopy(BASE)
    for path, value in change.items():
        node = c
        *head, last = path.split("__")
        for k in head:
            node = node[k]
        node[last] = value
    return c


# (name, context, expected comparison calls, expected value_comparison, expected verdict)
CASES = [
    ("all standings accepted", ctx(), 1, "equal", "matches_approval"),
    ("link standing not accepted", ctx(standing__observer__link_assertion="not_accepted"), 0, "not_performed", "indeterminate"),
    ("independence required, no basis", ctx(independence__required=True), 0, "not_performed", "indeterminate"),
    ("approved-value standing not accepted", ctx(standing__approver__approved_value="not_accepted"), 0, "not_performed", "indeterminate"),
    ("observation standing not accepted", ctx(standing__observer__observation="not_accepted"), 0, "not_performed", "indeterminate"),
]


def main():
    real = sd.compare_values
    calls = []

    def counted(*a):
        calls.append(a)
        return real(*a)

    sd.compare_values = counted
    failures = 0
    try:
        for name, c, want_calls, want_cmp, want_verdict in CASES:
            calls.clear()
            row = sd.appraise(CASE, KEYS, c)
            got = (len(calls), row["value_comparison"], row["verdict"])
            ok = got == (want_calls, want_cmp, want_verdict)
            failures += not ok
            print("%s  %-38s calls=%d value_comparison=%s verdict=%s" % ("ok  " if ok else "FAIL", name, *got))
        calls.clear()
        v2 = sd.evaluate(CASE, KEYS)
        ok = len(calls) == 1 and v2["verdict"] == "matches_approval"
        failures += not ok
        print("%s  %-38s calls=%d verdict=%s" % ("ok  " if ok else "FAIL", "default v2 mode (unchanged)", len(calls), v2["verdict"]))
    finally:
        sd.compare_values = real
    print("%d/%d" % (len(CASES) + 1 - failures, len(CASES) + 1))
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
