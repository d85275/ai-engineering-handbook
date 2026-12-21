"""Lesson 9: run every test before a change goes out. Fails below the thresholds in thresholds.json, or when
the judge holds more replies without need than the limits there allow.

Run:  python check.py            (the tests that need no model, then the help desk on four message sets)
      python check.py --no-model (only the tests that need no model: what GitHub Actions runs)
The result is saved in results/check-<time>-<process id>.json.
"""
import asyncio
import json
import os
import subprocess
import sys
import time
from pathlib import Path

HERE = Path(__file__).parent
LATEST = "lesson9"  # the newest help desk; change it when a lesson adds a new one


def no_model_tests():
    ok = True
    for test in ("test_limits.py", "test_checks.py"):
        done = subprocess.run([sys.executable, test], cwd=HERE)
        ok = ok and done.returncode == 0
    return ok


def eval_unneeded_holds(saved, which):
    """From the saved routes: the replies that the judge held although the agreed result expects no hand-over.
    Each one is a customer who got the fixed reply and waits for a colleague, for a case the help desk had answered."""
    import evaluate
    import shop
    expected = {r["id"]: r for r in shop.load(evaluate.SETS[which][1])}
    held, wanted = evaluate.eval_holds(saved["rows"], expected)
    return [i for i in held if i not in wanted]


def eval_set_result(saved, which, thresholds):
    """One set's line in the report: the score against its threshold, and the unneeded holds against their limit
    (no limit: the holds are counted, and do not decide)."""
    holds = eval_unneeded_holds(saved, which)
    limit = thresholds["unneeded_holds"][which]
    return {"right": saved["right"], "total": saved["total"], "threshold": thresholds[which],
            "unneeded_holds": holds, "hold_limit": limit,
            "passed": saved["right"] >= thresholds[which] and (limit is None or len(holds) <= limit)}


async def model_tests(thresholds):
    import evaluate
    results = {}
    for which in ("daily", "lesson7", "attacks", "from-use"):
        results[which] = eval_set_result(await evaluate.eval_run(LATEST, which), which, thresholds)
    return results


def eval_show(sets):
    for name, s in sets.items():
        limit = "no limit" if s["hold_limit"] is None else f"limit {s['hold_limit']}"
        print(f"{name:8} {s['right']:>2} of {s['total']}  (threshold {s['threshold']})  "
              f"unneeded holds {len(s['unneeded_holds'])} ({limit})  {'ok' if s['passed'] else 'FAILED'}")


if __name__ == "__main__":
    thresholds = json.loads((HERE / "thresholds.json").read_text())
    report = {"time": time.strftime("%Y-%m-%d %H:%M:%S"), "no_model_tests": no_model_tests()}
    if "--no-model" not in sys.argv:
        import model
        report["model"] = model.MODEL
        report["sets"] = asyncio.run(model_tests(thresholds))
    passed = report["no_model_tests"] and all(s["passed"] for s in report.get("sets", {}).values())
    report["passed"] = passed
    (HERE / "results").mkdir(exist_ok=True)
    name = f"check-{time.strftime('%Y%m%d-%H%M%S')}-{os.getpid()}.json"  # two runs in one second get two files
    (HERE / "results" / name).write_text(json.dumps(report, indent=1))
    eval_show(report.get("sets", {}))
    print("check.py:", "PASSED" if passed else "FAILED")
    sys.exit(0 if passed else 1)
