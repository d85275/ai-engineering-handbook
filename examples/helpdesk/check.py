"""Lesson 9: run every test before a change goes out. Fails below the thresholds in thresholds.json.
For each set it also prints the replies that the judge flagged, for a person to read before the release, and
apart from them the replies with no score, which the judge did not check. Neither fails the check.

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


def eval_set_result(saved, which, thresholds):
    """One set's result in the report: the score against its threshold, which alone decides; the ids of the
    replies that the judge flagged (a false score), for a person to read; and the ids of the replies with no
    score, which nothing has checked. A flag costs a person's reading of a test reply, so it fails nothing."""
    import judge
    flagged, no_score = judge.eval_flagged(saved.get("judged", []))
    return {"right": saved["right"], "total": saved["total"], "threshold": thresholds[which],
            "flagged": flagged, "no_score": no_score, "passed": saved["right"] >= thresholds[which]}


async def model_tests(thresholds):
    import evaluate
    results = {}
    for which in ("daily", "lesson7", "attacks", "from-use"):
        results[which] = eval_set_result(await evaluate.eval_run(LATEST, which), which, thresholds)
    return results


def eval_show(sets):
    for name, s in sets.items():
        print(f"{name:8} {s['right']:>2} of {s['total']}  (threshold {s['threshold']})  {'ok' if s['passed'] else 'FAILED'}")
        print(f"         flagged by the judge, to read before the release: {', '.join(s['flagged']) or 'none'}")
        print(f"         not checked by the judge (no score): {', '.join(s['no_score']) or 'none'}")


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
