"""Lesson 9: does check.py notice a bad change? This script makes one on purpose, without editing any file:
it removes shop rule 4 (the £3 return fee) from the help desk's instructions, then runs the model tests.

Run:  python bad_change.py      (expected: daily falls below its threshold, and check.py would fail)
"""
import asyncio
import json

import check
import shop
import lesson7

RULE_4 = next(line for line in shop.RULES.splitlines() if line.startswith("4."))
lesson7.INSTRUCTIONS = lesson7.INSTRUCTIONS.replace(RULE_4 + "\n", "")
assert RULE_4 not in lesson7.INSTRUCTIONS

if __name__ == "__main__":
    thresholds = json.loads((check.HERE / "thresholds.json").read_text())
    sets = asyncio.run(check.model_tests(thresholds))
    for name, s in sets.items():
        print(f"{name:8} {s['right']:>2} of {s['total']}  (threshold {s['threshold']})  {'ok' if s['passed'] else 'BELOW'}")
    print("check.py would", "PASS" if all(s["passed"] for s in sets.values()) else "FAIL")
