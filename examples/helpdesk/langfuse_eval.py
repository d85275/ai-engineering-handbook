"""Lessons 4 and 6: the same tests in Langfuse. Plain Python (evaluate.py) stays the first way.

Run:  python langfuse_eval.py upload          (once: the 30 daily messages and the owner's results, as a dataset)
      python langfuse_eval.py run stage3      (an experiment: run one stage on every item, check it with evaluate.check)
      python langfuse_eval.py run stage4      (then compare the two experiments in Langfuse)
      python langfuse_eval.py traces stage6 --lesson6   (Lesson 6: send each run's steps to Langfuse as a trace)

Needs LANGFUSE_PUBLIC_KEY, LANGFUSE_SECRET_KEY and LANGFUSE_BASE_URL in the environment (see README.md).
Only made-up data is sent.
"""
import asyncio
import importlib
import re
import sys

from langfuse import Evaluation, Langfuse

from model import MODEL

import evaluate
import shop

DATASET = "helpdesk-daily"


def upload(lf):
    lf.create_dataset(name=DATASET, description="The 30 daily messages of the help desk, with the owner's results.")
    expected = {r["id"]: r for r in shop.load("owner_results.json")}
    for m in shop.load("messages.json"):
        lf.create_dataset_item(dataset_name=DATASET, id=f"daily-{m['id']}", input=m,
                               expected_output=expected[m["id"]], metadata={"id": m["id"]})
    print(f"Dataset {DATASET}: {len(expected)} items.")


def run(lf, stage_name):
    stage = importlib.import_module(stage_name)
    number = int(re.match(r"stage(\d+)", stage_name).group(1))

    async def task(*, item, **kwargs):
        return await stage.write_answer(item.input)

    def right(*, input, output, expected_output, **kwargs):
        problems = evaluate.check(output, expected_output, number)
        return Evaluation(name="right", value=not problems, data_type="BOOLEAN", comment="; ".join(problems) or None)

    def pass_rate(*, item_results, **kwargs):
        values = [e.value for r in item_results for e in r.evaluations if e.name == "right"]
        return Evaluation(name="pass_rate", value=sum(values) / len(values) if values else 0)

    result = lf.get_dataset(DATASET).run_experiment(
        name=stage_name, task=task, evaluators=[right], run_evaluators=[pass_rate], max_concurrency=4)
    print(result.format())


async def traces(lf, stage_name, which):
    """Run a stage and send each message's steps to Langfuse: one trace per message."""
    stage = importlib.import_module(stage_name)
    messages, _ = evaluate.SETS[which]
    for m in shop.load(messages):
        draft = await stage.write_answer(m)
        with lf.start_as_current_observation(name=f"{stage_name} {m['id']}", as_type="agent", input=m) as root:
            for number, step in enumerate(draft.get("steps", []), 1):  # numbered: the steps carry no times
                with lf.start_as_current_observation(name=f"{number}. {step['tool']}", as_type="tool",
                                                     input={k: v for k, v in step.items() if k != "tool"}):
                    pass
            with lf.start_as_current_observation(name="model", as_type="generation", model=MODEL,
                                                 usage_details={"input": draft.get("input_tokens", 0),
                                                                "output": draft.get("output_tokens", 0)}):
                pass
            root.update(output=draft, metadata={"turns": draft.get("turns"), "seconds": draft.get("seconds")})
        print(m["id"], "sent")
    lf.flush()


if __name__ == "__main__":
    langfuse = Langfuse()
    if not langfuse.auth_check():
        sys.exit("Langfuse keys are missing or wrong: see README.md.")
    if sys.argv[1] == "upload":
        upload(langfuse)
    elif sys.argv[1] == "run":
        run(langfuse, sys.argv[2])
    elif sys.argv[1] == "traces":
        which = next((w for w in evaluate.SETS if "--" + w in sys.argv), "daily")
        asyncio.run(traces(langfuse, sys.argv[2], which))
    langfuse.flush()
