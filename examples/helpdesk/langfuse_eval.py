"""Lessons 5 and 7: the same tests in Langfuse. Plain Python (evaluate.py) stays the first way.

Run:  python langfuse_eval.py upload          (once: the 30 daily messages and the owner's results, as a dataset)
      python langfuse_eval.py run stage3      (an experiment: run one stage on every item, check it with evaluate.eval_answer)
      python langfuse_eval.py run stage5      (then compare the two experiments in Langfuse)
      python langfuse_eval.py traces stage7 --lesson7   (Lesson 7: send each run's steps to Langfuse as a trace)

Needs LANGFUSE_PUBLIC_KEY, LANGFUSE_SECRET_KEY and LANGFUSE_BASE_URL in the environment (see README.md).
Only made-up data is sent.
"""
import asyncio
import importlib
import re
import sys

from langfuse import Evaluation, Langfuse

from model import MODEL, ModelError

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


def eval_experiment(lf, stage_name):
    stage = importlib.import_module(stage_name)
    number = int(re.match(r"stage(\d+)", stage_name).group(1))

    async def eval_task(*, item, **kwargs):
        """The output that Langfuse stores: the model's answer, and the route (what the customer got)."""
        try:
            answer, error = await stage.write_answer(item.input), None
        except ModelError as e:  # as in eval_run(): the case goes to a colleague, and the item counts as wrong
            answer, error = None, f"model error: {e}"
        return {"answer": answer, "error": error, "route": await evaluate.eval_route(number, item.input, answer)}

    def eval_right(*, input, output, expected_output, **kwargs):
        if output["answer"] is None:
            problems = [output["error"]]
        else:
            problems = evaluate.eval_answer(output["answer"], expected_output, number)
        return Evaluation(name="right", value=not problems, data_type="BOOLEAN", comment="; ".join(problems) or None)

    def eval_pass_rate(*, item_results, **kwargs):
        values = [e.value for r in item_results for e in r.evaluations if e.name == "right"]
        return Evaluation(name="pass_rate", value=sum(values) / len(values) if values else 0,
                          comment=f"{sum(values)} of {len(values)} right")

    result = lf.get_dataset(DATASET).run_experiment(
        name=stage_name, task=eval_task, evaluators=[eval_right], run_evaluators=[eval_pass_rate],
        max_concurrency=4)
    print(result.format())


async def traces(lf, stage_name, which):
    """Run a stage and send each message's steps to Langfuse: one trace per message."""
    stage = importlib.import_module(stage_name)
    messages, _ = evaluate.SETS[which]
    for m in shop.load(messages):
        answer = await stage.write_answer(m)
        with lf.start_as_current_observation(name=f"{stage_name} {m['id']}", as_type="agent", input=m) as root:
            for number, step in enumerate(answer.get("steps", []), 1):  # numbered: the steps carry no times
                with lf.start_as_current_observation(name=f"{number}. {step['tool']}", as_type="tool",
                                                     input={k: v for k, v in step.items() if k != "tool"}):
                    pass
            with lf.start_as_current_observation(name="model", as_type="generation", model=MODEL,
                                                 usage_details={"input": answer.get("input_tokens", 0),
                                                                "output": answer.get("output_tokens", 0)}):
                pass
            root.update(output=answer, metadata={"turns": answer.get("turns"), "seconds": answer.get("seconds")})
        print(m["id"], "sent")
    lf.flush()


if __name__ == "__main__":
    langfuse = Langfuse()
    if not langfuse.auth_check():
        sys.exit("Langfuse keys are missing or wrong: see README.md.")
    if sys.argv[1] == "upload":
        upload(langfuse)
    elif sys.argv[1] == "run":
        eval_experiment(langfuse, sys.argv[2])
    elif sys.argv[1] == "traces":
        which = next((w for w in evaluate.SETS if "--" + w in sys.argv), "daily")
        asyncio.run(traces(langfuse, sys.argv[2], which))
    langfuse.flush()
