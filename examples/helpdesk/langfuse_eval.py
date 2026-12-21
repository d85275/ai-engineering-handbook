"""Lessons 5 and 7: the same tests in Langfuse. Plain Python (evaluate.py) stays the first way.

Run:  python langfuse_eval.py upload          (once: the 30 daily messages and the owner's results, as a dataset)
      python langfuse_eval.py run lesson3      (an experiment: run one lesson's help desk on every item, check it with evaluate.eval_answer)
      python langfuse_eval.py run lesson5      (then compare the two experiments in Langfuse)
      python langfuse_eval.py traces lesson7 --lesson7   (Lesson 7: send each run's steps to Langfuse as a trace)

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


def eval_upload(lf):
    """Store the main test set and the agreed results in Langfuse, as a dataset. Run it again when they change."""
    lf.create_dataset(name=DATASET, description="The 30 daily messages of the help desk, with the owner's results.")
    expected = {r["id"]: r for r in shop.load("owner_results.json")}
    for m in shop.load("messages.json"):
        lf.create_dataset_item(dataset_name=DATASET, id=f"daily-{m['id']}", input=m,
                               expected_output=expected[m["id"]], metadata={"id": m["id"]})
    print(f"Dataset {DATASET}: {len(expected)} items.")


def eval_experiment(lf, lesson_name):
    help_desk = importlib.import_module(lesson_name)
    number = int(re.match(r"lesson(\d+)", lesson_name).group(1))

    async def eval_task(*, item, **kwargs):
        """The output that Langfuse stores: the model's answer, and the route (what the customer got)."""
        evaluate.eval_own_state(number, item.input)
        try:
            answer, error = await help_desk.write_answer(item.input), None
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
        name=lesson_name, task=eval_task, evaluators=[eval_right], run_evaluators=[eval_pass_rate],
        max_concurrency=4)
    print(result.format())


async def eval_traces(lf, lesson_name, which):
    """Run a lesson's help desk once more and send each message's steps to Langfuse: one trace per message.
    Only this script talks to Langfuse, and it sends the steps after the run. So the steps carry
    no times of their own, and they are numbered."""
    help_desk = importlib.import_module(lesson_name)
    messages, _ = evaluate.SETS[which]
    for m in shop.load(messages):
        try:
            answer, steps = await help_desk.write_answer(m), None
        except ModelError as e:  # the run failed: send the steps that were made, and the error
            answer, steps = {"error": str(e)}, getattr(e, "steps", [])
        if steps is None:
            steps = answer.get("steps", [])
        with lf.start_as_current_observation(name=f"{lesson_name} {m['id']}", as_type="agent", input=m) as root:
            for number, step in enumerate(steps, 1):
                with lf.start_as_current_observation(
                        name=f"{number}. {step['tool']}", as_type="tool",
                        input={k: v for k, v in step.items() if k not in ("tool", "result")}) as call:
                    call.update(output=step.get("result"))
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
        eval_upload(langfuse)
    elif sys.argv[1] == "run":
        eval_experiment(langfuse, sys.argv[2])
    elif sys.argv[1] == "traces":
        which = next((w for w in evaluate.SETS if "--" + w in sys.argv), "daily")
        asyncio.run(eval_traces(langfuse, sys.argv[2], which))
    langfuse.flush()
