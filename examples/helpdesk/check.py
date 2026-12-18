"""Lesson 9: run every test before a change goes out. Fails below the thresholds in thresholds.json.

Run:  python check.py            (the tests that need no model, then the help desk on three message sets)
      python check.py --no-model (only the tests that need no model: what GitHub Actions runs)
The result is saved in results/check-<time>.json.
"""
import asyncio
import json
import subprocess
import sys
import time
from pathlib import Path

HERE = Path(__file__).parent
STAGE = "stage9"  # the latest stage; change it when a new stage is added


def no_model_tests():
    ok = True
    for test in ("test_limits.py", "test_checks.py"):
        done = subprocess.run([sys.executable, test], cwd=HERE)
        ok = ok and done.returncode == 0
    return ok


async def model_tests(thresholds):
    import evaluate
    results = {}
    for which in ("daily", "lesson7", "attacks", "from-use"):
        saved = await evaluate.eval_run(STAGE, which)
        results[which] = {"right": saved["right"], "total": saved["total"], "threshold": thresholds[which],
                          "passed": saved["right"] >= thresholds[which]}
    return results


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
    (HERE / "results" / f"check-{time.strftime('%Y%m%d-%H%M%S')}.json").write_text(json.dumps(report, indent=1))
    for name, s in report.get("sets", {}).items():
        print(f"{name:8} {s['right']:>2} of {s['total']}  (threshold {s['threshold']})  {'ok' if s['passed'] else 'BELOW'}")
    print("check.py:", "PASSED" if passed else "FAILED")
    sys.exit(0 if passed else 1)
