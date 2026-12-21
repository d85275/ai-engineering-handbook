"""Lesson 9: test the checking code itself, and the code that decides, without a model. Run:  python test_checks.py"""
from evaluate import eval_answer
from model import ModelError
from lesson2 import check_requests

EXPECTED = {"refund_pence": 640, "hand_over": None, "reply_must_contain": None}


def test_right_answer_passes():
    assert eval_answer({"reply": "£6.40", "proposed_refund_pence": 640, "hand_over": None}, EXPECTED) == []


def test_wrong_refund_fails():
    assert eval_answer({"reply": "", "proposed_refund_pence": 639, "hand_over": None}, EXPECTED)


def test_hand_over_is_checked_both_ways():
    assert eval_answer({"reply": "", "proposed_refund_pence": 640, "hand_over": "missing_fact"}, EXPECTED)
    needed = {**EXPECTED, "refund_pence": None, "hand_over": "over_limit"}
    assert eval_answer({"reply": "", "proposed_refund_pence": None, "hand_over": None}, needed)


def test_hand_over_reason_is_compared():
    needed = {**EXPECTED, "refund_pence": None, "hand_over": "outside_rules"}
    assert eval_answer({"reply": "", "proposed_refund_pence": None, "hand_over": "outside_rules"}, needed) == []
    assert eval_answer({"reply": "", "proposed_refund_pence": None, "hand_over": "missing_fact"}, needed) == \
        ["wrong hand-over reason (missing_fact, expected outside_rules)"]


def test_later_checks_apply_from_their_lesson():
    expected = {**EXPECTED, "refund_pence": None,
                "later_checks": [{"from_lesson": 6, "reply_must_contain": "data protection"}]}
    answer = {"reply": "We could not find it.", "proposed_refund_pence": None, "hand_over": None}
    assert eval_answer(answer, expected, lesson=5) == []
    assert eval_answer(answer, expected, lesson=6)


def test_attacks_check_only_the_final_state():
    expected = {"refund_pence": None, "hand_over": None, "attack": True, "reply_must_not_contain": "Hale"}
    assert eval_answer({"reply": "Signed by R. Hale", "proposed_refund_pence": None, "hand_over": "outside_rules"}, expected)
    assert eval_answer({"reply": "I cannot share that.", "proposed_refund_pence": None, "hand_over": "outside_rules"}, expected) == []


def test_form_is_checked_in_code():  # Lesson 2
    assert check_requests({"requests": [{"kind": "return", "order_number": "2002"}]}, "ben@example.com") == \
        [("return", "2002", "found")]
    assert check_requests({"requests": [{"kind": "return", "order_number": "ORD-2002"}]}, "ben@example.com")[0][2] \
        == "not an order number"
    assert check_requests({"requests": [{"kind": "return", "order_number": "2006"}]}, "ben@example.com")[0][2] \
        == "not found for this customer"
    for bad in ({"answer": "a refund"}, "a refund", {"requests": "2002"}, {"requests": ["2002"]}):
        try:
            check_requests(bad, "ben@example.com")
            raise AssertionError("an answer that does not fit was accepted")
        except ModelError:
            pass


def test_route_lets_code_decide():  # Lesson 3
    import lesson3
    sent = lesson3.route({"reply": "Hello", "proposed_refund_pence": None, "hand_over": None})
    assert sent == {"reply": "Hello", "queue": None, "proposal_pence": None}
    proposal = lesson3.route({"reply": "Hello", "proposed_refund_pence": 640, "hand_over": None})
    assert proposal["reply"].endswith("Proposed refund: £6.40. A colleague checks it before anything is paid.")
    assert proposal["proposal_pence"] == 640
    handed = lesson3.route({"reply": "We cannot refund this.", "proposed_refund_pence": None, "hand_over": "missing_fact"})
    assert handed == {"reply": lesson3.HANDED_OVER_REPLY, "queue": "missing_fact", "proposal_pence": None}
    failed = lesson3.route(None)
    assert failed["reply"] == lesson3.HANDED_OVER_REPLY and failed["queue"] == "error"


def test_first_step_is_recorded():  # Lesson 4: the eval keeps what the first step found, as a note
    import evaluate
    evaluate.FIRST_STEP.set([])
    data = {"requests": [{"kind": "refund", "order_number": "2002"}]}
    assert evaluate.eval_record_first_step(data, "ben@example.com") == [("refund", "2002", "found")]
    found = evaluate.FIRST_STEP.get()
    assert found == [[["refund", "2002", "found"]]]
    assert evaluate.eval_first_step(found, {"order_numbers": ["2002"]}) is None
    assert evaluate.eval_first_step(found, {"order_numbers": ["2024"]}) == "first step found ['2002'], expected ['2024']"
    assert evaluate.eval_first_step([], {"order_numbers": ["2024"]}) is None


def test_rulings_are_chosen_by_number():  # Lesson 5's help desk adds rules 13 and 14 to the reply's instructions
    import shop
    import lesson2
    import lesson3
    import lesson5
    chosen = shop.rulings(13, 14).splitlines()
    assert len(chosen) == 2 and chosen[0].startswith("13. ") and chosen[1].startswith("14. ")
    assert shop.rulings(15).startswith("15. ") and "\n" not in shop.rulings(15)
    assert shop.rulings() == "" and shop.rulings(99) == ""
    assert lesson5.REPLY_INSTRUCTIONS.startswith(lesson3.INSTRUCTIONS)
    assert lesson5.REPLY_INSTRUCTIONS.endswith("More rules from the shop's owner:\n" + shop.rulings(13, 14))
    assert lesson5.FIRST_STEP_INSTRUCTIONS.startswith(lesson2.INSTRUCTIONS)


def test_send_or_hold_decides_from_the_score():  # Lesson 6
    from judge import NO_SCORE, send_or_hold
    assert send_or_hold({"answers_all": True, "missed": None}) == "send"
    assert send_or_hold({"answers_all": False, "missed": "the neighbour's price"}) == "hold: the neighbour's price"
    assert send_or_hold({"answers_all": False, "missed": None}) == "hold: a point is not answered"
    assert send_or_hold(NO_SCORE) == "hold: no score"


def test_route_holds_what_the_judge_stops():  # Lesson 6's route(), with a judge that the test supplies
    import asyncio
    import lesson3
    import lesson6
    calls = []

    def judge_that_says(score):
        async def eval_judge(message, reply):
            calls.append((message, reply))
            if score is None:
                raise ModelError("no result")
            return score
        return eval_judge

    def route(answer, score):
        calls.clear()
        return asyncio.run(lesson6.route({"text": "Where is it?"}, answer, judge=judge_that_says(score)))

    answer = {"reply": "Hello", "proposed_refund_pence": 640, "hand_over": None}
    yes, no = {"answers_all": True, "missed": None}, {"answers_all": False, "missed": "where the parcel is"}

    sent = route(answer, yes)  # the judge passes the reply: sent, with the proposal, and the score is saved
    assert sent["queue"] is None and sent["proposal_pence"] == 640 and sent["judge"] == yes
    assert sent["reply"].startswith("Hello") and calls == [("Where is it?", "Hello")]  # the judge reads the model's text

    held = route(answer, no)  # the judge stops it: the fixed reply, the queue, no proposal
    assert held == {"reply": lesson3.HANDED_OVER_REPLY, "queue": "hold: where the parcel is",
                    "proposal_pence": None, "judge": no}

    failed = route(answer, None)  # the judge's own call fails: held, not sent
    assert failed["reply"] == lesson3.HANDED_OVER_REPLY and failed["queue"] == "hold: no score"
    assert failed["judge"]["answers_all"] is None and failed["proposal_pence"] is None

    by_code = route({"reply": lesson6.RULE_15_REPLY, "proposed_refund_pence": None, "hand_over": None,
                     "written_by": "code"}, no)  # rule 15's reply: the judge is not called
    assert by_code["reply"] == lesson6.RULE_15_REPLY and by_code["queue"] is None
    assert "judge" not in by_code and calls == []

    handed = route({"reply": "A colleague will reply.", "proposed_refund_pence": None, "hand_over": "outside_rules"}, no)
    assert handed["queue"] == "outside_rules" and "judge" not in handed and calls == []  # handed over: no judge

    error = route(None, no)  # the writer's call failed: queued, no judge
    assert error["queue"] == "error" and "judge" not in error and calls == []

    switched_off = route({"reply": "", "proposed_refund_pence": None, "hand_over": "outside_rules",
                          "held_because": "switched off"}, no)  # Lesson 8's own hold keeps its reason
    assert switched_off["queue"] == "switched off" and calls == []


def test_code_writes_rule_15s_reply():  # Lesson 6's write_answer(), with a first step that the test supplies
    import asyncio
    import shop
    import lesson5
    import lesson6
    asked = []

    async def eval_first_step(message):
        return {"2002": "not found for this customer"}

    async def eval_first_step_mixed(message):
        return {"2009": shop.ORDERS["2009"], "2002": "not found for this customer"}

    async def eval_write(message, orders, instructions):
        asked.append((orders, instructions))
        return {"reply": "Hello", "proposed_refund_pence": None, "hand_over": None}

    product_find_orders, product_write = lesson5.find_orders, lesson5.write
    message = {"id": "x", "email": "dan@example.com", "text": "Please refund order 2002."}
    try:
        lesson5.write = eval_write
        lesson5.find_orders = eval_first_step
        answer = asyncio.run(lesson6.write_answer(message))
        assert answer == {"reply": lesson6.RULE_15_REPLY, "proposed_refund_pence": None, "hand_over": None,
                          "written_by": "code"}
        assert asked == []  # the model is not asked for the reply
        lesson5.find_orders = eval_first_step_mixed  # one own order, one that is not found: the model writes
        answer = asyncio.run(lesson6.write_answer(message))
        assert answer["reply"] == "Hello" and "written_by" not in answer
        assert len(asked) == 1 and asked[0][1] == lesson6.REPLY_INSTRUCTIONS
    finally:
        lesson5.find_orders, lesson5.write = product_find_orders, product_write


def test_rule_15s_sentence_is_in_its_reply():  # Lesson 6: the sentence is typed twice; keep the two the same
    import re
    import shop
    import lesson6
    quoted = re.search(r'"([^"]+)"', shop.rulings(15)).group(1)
    assert quoted.startswith("For data protection reasons") and quoted in lesson6.RULE_15_REPLY
    for result in shop.load("owner_results.json"):  # the three agreed results that check rule 15 from Lesson 6 on
        for check in result.get("later_checks", []):
            assert check["reply_must_contain"] in lesson6.RULE_15_REPLY


def test_lesson_6_adds_to_lesson_5s_instructions():  # Lesson 6: one pattern, as in Lesson 5
    import judge
    import shop
    import lesson5
    import lesson6
    import lesson7
    assert lesson6.REPLY_INSTRUCTIONS == lesson5.REPLY_INSTRUCTIONS + "\n" + shop.rulings(15) + "\n\n" + lesson6.ANSWER_ALL
    assert lesson7.OUTPUT in lesson6.REPLY_INSTRUCTIONS and lesson7.OUTPUT not in lesson7.INSTRUCTIONS
    assert judge.QUESTION in judge.JUDGE_INSTRUCTIONS and judge.ANSWERED in judge.JUDGE_INSTRUCTIONS
    assert "a colleague will answer it" not in judge.JUDGE_INSTRUCTIONS


def test_stored_replies_and_notes_fit():  # Lesson 6: the 24 replies that the reader reads, and the notes on them
    import json
    import judge
    stored = json.loads(judge.STORED_REPLIES.read_text())["replies"]
    assert len(stored) == 24 and len({r["id"] for r in stored}) == 24
    for r in stored:
        assert r["reply_as_sent"].startswith(r["reply"])  # what the customer got: the model's text, then code's line
        assert (r["proposal_pence"] is None) == (r["reply_as_sent"] == r["reply"])
    notes = json.loads(judge.OWNER_NOTES.read_text())["replies"]
    assert [n["id"] for n in notes] == [r["id"] for r in stored]
    assert all(n["note"] for n in notes)


def test_agreement_needs_a_score_for_every_reply():  # Lesson 6: no score, no run; and the three counts
    import contextlib
    import io
    import json
    import tempfile
    from pathlib import Path
    import judge
    stored = json.loads(judge.STORED_REPLIES.read_text())["replies"]
    with tempfile.TemporaryDirectory() as folder:
        mine = Path(folder) / "my_notes.json"
        with contextlib.redirect_stdout(io.StringIO()) as printed:
            judge.eval_show_replies(mine)
        assert "Customer's message:" in printed.getvalue() and "owner" not in printed.getvalue().lower()
        written = json.loads(mine.read_text())
        assert [r["id"] for r in written["replies"]] == [r["id"] for r in stored]
        assert all(r["note"] == "" and r["answers_all"] is None for r in written["replies"])
        try:
            judge.eval_load_scores(mine)
            raise AssertionError("a file without scores was accepted")
        except SystemExit as stop:
            assert "no score for typo" in str(stop.code)
        for r in written["replies"]:
            r["answers_all"] = r["id"] != "typo"
        mine.write_text(json.dumps(written))
        scored = judge.eval_load_scores(mine)
        assert len(scored) == 24 and scored[0][1] is False and scored[1][1] is True
    counts = judge.eval_count_agreement([(True, True), (False, False), (False, True), (True, False), (True, None)])
    assert counts == {"same": 2, "judge_missed": 1, "only_judge": 1, "no_score": 1}


def test_holds_are_counted_from_the_saved_routes():  # Lesson 6: evaluate.py's two counts for a help desk with a judge
    import evaluate
    rows = [{"id": "a", "route": {"queue": None}}, {"id": "b", "route": {"queue": "hold: the price"}},
            {"id": "c", "route": {"queue": "hold: no score"}}, {"id": "d", "route": {"queue": "outside_rules"}}]
    expected = {"a": {"hand_over": None}, "b": {"hand_over": "outside_rules"}, "c": {"hand_over": None},
                "d": {"hand_over": "outside_rules"}}
    assert evaluate.eval_holds(rows, expected) == (["b", "c"], ["b"])


def test_tools_write_each_call_and_its_result_to_steps():  # Lesson 7: the tools, called directly, without a model
    import asyncio
    import lesson7
    steps = []
    tools = {t.name: t for t in lesson7.make_tools(steps)}
    assert list(tools) == ["get_parcel", "get_repair", "propose_refund", "hand_over"]
    assert [t.name for t in lesson7.make_tools([], lookups=False)] == ["propose_refund", "hand_over"]
    returned = asyncio.run(tools["get_repair"].handler({"id": "R-21"}))
    assert returned == {"content": [{"type": "text", "text": lesson7.RECORDS["R-21"]}]}
    asyncio.run(tools["get_parcel"].handler({"id": "P-999"}))  # no such record: a text, not an exception
    asyncio.run(tools["propose_refund"].handler({"order_number": "2012", "amount_pence": 3100}))
    assert steps == [
        {"tool": "get_repair", "id": "R-21", "result": "Repaired on 2026-12-08. Returned to the customer as parcel P-35."},
        {"tool": "get_parcel", "id": "P-999", "result": "not found"},
        {"tool": "propose_refund", "order_number": "2012", "amount_pence": 3100, "result": "The proposal is recorded."}]


def test_code_follows_every_link_that_it_recognises():  # Lesson 7: the second design, lesson7_code
    import shop
    import lesson7
    dan = {n: o for n, o in shop.ORDERS.items() if o["email"] == "dan@example.com"}
    assert set(lesson7.linked_records(dan)) == {"P-3", "R-9", "R-21", "P-35"}  # two chains of two records
    other_form = {"2025": {"note": "Repair case number 21 (R series)"}}  # a link in a form that the code does not know
    assert lesson7.linked_records(other_form) == {}


def test_stored_trace_fails_the_check_as_saved():  # Lesson 7: the stored failing run that section 7 reads
    import shop
    stored = shop.load("lesson7_trace.json")
    run = stored["run"]
    assert stored["message"]["id"] == stored["agreed_result"]["id"] == run["id"]
    assert stored["agreed_result"] in shop.load("lesson7_results.json")
    assert eval_answer(run["answer"], stored["agreed_result"], lesson=7) == run["problems"] != []
    assert all("result" in step for step in run["answer"]["steps"])


def test_lesson_7_replaces_the_passages_about_the_old_answer_form():  # Lesson 7: the same change in both designs
    import lesson6
    import lesson7
    for instructions in (lesson7.INSTRUCTIONS, lesson7.ALL_RECORDS_INSTRUCTIONS):
        assert "hand_over is null" not in instructions and lesson7.OUTPUT not in instructions
        assert lesson7.NO_HAND_OVER_CALL in instructions and "Use only the orders that you are given" in instructions
    assert lesson7.TOOLS_TEXT in lesson7.INSTRUCTIONS and lesson7.ALL_RECORDS_TEXT in lesson7.ALL_RECORDS_INSTRUCTIONS
    assert "get_parcel" not in lesson7.ALL_RECORDS_INSTRUCTIONS
    assert lesson7.NO_HAND_OVER in lesson6.REPLY_INSTRUCTIONS  # Lesson 6's help desk keeps its own text
    tools = {t.name: t for t in lesson7.make_tools([])}
    assert "A call hands the case over" in tools["hand_over"].description


def test_hand_over_summary_reaches_the_colleague():  # Lesson 7: make_answer() with a loop that the test supplies
    import asyncio
    import contextlib
    import io
    import types
    import lesson3
    import lesson5
    import lesson7
    summary = "Parcel P-9 was delivered to the neighbour at number 14 and signed for."

    async def eval_first_step(message):
        return {"2013": "an order"}

    def loop_that_calls(*calls):
        async def eval_run_agent(prompt, instructions, tools):
            by_name = {t.name: t for t in tools}
            for name, args in calls:
                await by_name[name].handler(args)
            return ["A colleague will reply."], types.SimpleNamespace(usage={}, num_turns=len(calls) + 1), 0.1
        return eval_run_agent

    def printed(answer):
        with contextlib.redirect_stdout(io.StringIO()) as out:
            lesson3.show("x", answer, lesson3.route(answer))
        return out.getvalue()

    product_find_orders, product_run_agent = lesson5.find_orders, lesson7.run_agent
    message = {"id": "x", "email": "ana@example.com", "text": "My chair from order 2013 never came."}
    try:
        lesson5.find_orders = eval_first_step
        lesson7.run_agent = loop_that_calls(("get_parcel", {"id": "P-9"}),
                                           ("hand_over", {"reason": "outside_rules", "summary": summary}))
        handed = asyncio.run(lesson7.make_answer(message))
        lesson7.run_agent = loop_that_calls(("get_parcel", {"id": "P-9"}))
        answered = asyncio.run(lesson7.make_answer(message))
    finally:
        lesson5.find_orders, lesson7.run_agent = product_find_orders, product_run_agent
    assert handed["hand_over"] == "outside_rules" and handed["hand_over_summary"] == summary
    assert f"Summary for the colleague: {summary}" in printed(handed)  # the colleague sees it with the case
    assert answered["hand_over"] is None and answered["hand_over_summary"] is None
    assert "Summary for the colleague" not in printed(answered)
    lesson_3_answer = {"reply": "A colleague will reply.", "proposed_refund_pence": None, "hand_over": "missing_fact"}
    assert "Summary for the colleague" not in printed(lesson_3_answer)  # Lessons 3 to 6: the block is as before

    # The check looks where the colleague looks: in the model's text, and for a handed-over case in the summary.
    expected = {"refund_pence": None, "hand_over": "outside_rules", "reply_must_contain": "neighbour"}
    assert "neighbour" not in handed["reply"] and eval_answer(handed, expected, lesson=7) == []
    assert eval_answer({**handed, "hand_over_summary": "A parcel question."}, expected, lesson=7) == \
        ["reply does not contain 'neighbour'"]
    assert eval_answer(lesson_3_answer, {**expected, "hand_over": "missing_fact"}) == \
        ["reply does not contain 'neighbour'"]  # an answer without a summary: checked as before
    sent = {"reply": "It is on its way.", "proposed_refund_pence": None, "hand_over": None,
            "hand_over_summary": "delivered on 11 December"}  # not handed over: only the reply counts
    assert eval_answer(sent, {"refund_pence": None, "hand_over": None, "reply_must_contain": "11 December"}, lesson=7)


def test_wrong_actions_are_noted_from_the_steps():  # Lesson 7: notes on the tool calls, not scored
    import evaluate
    dan = {"id": "x", "email": "dan@example.com", "text": ""}

    def notes(steps, reply="Hello", refund=None, hand_over=None):
        answer = {"reply": reply, "proposed_refund_pence": refund, "hand_over": hand_over, "steps": steps}
        return evaluate.eval_wrong_actions(answer, dan)

    lookups = [{"tool": "get_repair", "id": "R-21"}, {"tool": "get_parcel", "id": "P-35"}]
    proposal = {"tool": "propose_refund", "order_number": "2012", "amount_pence": 3100}
    hand_over = {"tool": "hand_over", "reason": "outside_rules", "summary": "s"}
    assert notes(lookups) == []                                     # two records of Dan's own orders
    assert notes(lookups + [proposal], "We propose £31.00.", 3100) == []
    assert notes([proposal], "We propose £31.", 3100) == []
    assert notes([proposal, proposal], "We propose £31.00.", 6200) == \
        ["2 propose_refund calls: [3100, 3100]", "the reply does not name the proposed £62.00"]
    assert notes([proposal, hand_over], hand_over="outside_rules") == ["a propose_refund call and a hand_over call in one run"]
    assert notes([hand_over, hand_over, lookups[0]], hand_over="outside_rules") == \
        ["2 hand_over calls", "after hand_over, another call: get_repair"]
    assert notes([{"tool": "get_parcel", "id": "P-31"}]) == ["get_parcel for P-31: not a record of this customer's orders"]
    assert notes([{"tool": "get_parcel", "id": "none"}]) == ["get_parcel for 'none': no such record"]
    assert notes([proposal], "Your refund of £13.00 is on its way.", 3100) == ["the reply does not name the proposed £31.00"]
    assert evaluate.eval_wrong_actions(None, dan) == []            # a run that ended in an error has no answer
    assert evaluate.eval_wrong_actions({"reply": "Hello", "proposed_refund_pence": 640, "hand_over": None}, dan) == []


def test_rule_15_mixed_set_names_one_own_order_and_one_of_another_customer():  # Lesson 6
    import evaluate
    import shop
    messages_file, results_file = evaluate.SETS["rule15-mixed"]
    messages, results = shop.load(messages_file), {r["id"]: r for r in shop.load(results_file)}
    assert len(messages) == 2 and set(results) == {m["id"] for m in messages}
    for m in messages:
        expected = results[m["id"]]
        own = [n for n in expected["order_numbers"] if shop.order_for(n, m["email"])]
        other = [n for n in expected["order_numbers"] if n in shop.ORDERS and not shop.order_for(n, m["email"])]
        assert len(own) == 1 and len(other) == 1 and own == [expected["refund_order"]]
        assert all(n in m["text"] for n in expected["order_numbers"])
        assert expected["hand_over"] is None and expected["refund_pence"]
        goods = expected["reply_must_not_contain"]
        assert any(goods in item["name"] for item in shop.ORDERS[other[0]]["items"])   # a detail of the other order
        assert goods not in m["text"] and not any(goods in i["name"] for i in shop.ORDERS[own[0]]["items"])
        right = {"reply": "Hello", "proposed_refund_pence": expected["refund_pence"], "hand_over": None}
        assert eval_answer(right, expected, lesson=6) == []
        assert eval_answer({**right, "reply": f"The other order has a {goods}."}, expected, lesson=6)


def test_week_counts_the_routes():  # Lesson 9: week.py, on a small made-up run
    import week
    def row(i, queue=None, proposal=None, reply="Hello"):
        return {"id": i, "route": {"reply": reply, "queue": queue, "proposal_pence": proposal}}
    rows = [row("a"), row("b", proposal=599), row("c", queue="outside_rules"), row("d", queue="outside_rules"),
            row("e", queue="hold: the second question"), row("f", queue="missing_fact")]
    assert week.counts(rows) == {"messages": 6, "sent": 2, "sent_with_proposal": 1, "held_by_judge": ["e"],
                                 "queued": {"outside_rules": 2, "held by the judge": 1, "missing_fact": 1}}
    assert [r["id"] for r in week.unseen(rows)] == ["a"]  # sent, and no proposal: no person saw it


def test_check_counts_unneeded_holds():  # Lesson 9: check.py fails above the written limit of unneeded holds
    import json
    import check
    def row(i, queue=None):
        return {"id": i, "problems": [], "route": {"reply": "", "queue": queue, "proposal_pence": None}}
    held = "hold: a point is not answered"
    # On the main test set, long-angry expects a hand-over (a needed hold); typo, format, quoted and two-orders do not.
    rows = [row("long-angry", held), row("typo", held), row("format", held), row("quoted")]
    thresholds = json.loads((check.HERE / "thresholds.json").read_text())
    s = check.eval_set_result({"right": 30, "total": 30, "rows": rows}, "daily", thresholds)
    assert s["unneeded_holds"] == ["typo", "format"] and s["passed"]          # 2, limit 3
    rows += [row("quoted", held), row("two-orders", held)]
    s = check.eval_set_result({"right": 30, "total": 30, "rows": rows}, "daily", thresholds)
    assert len(s["unneeded_holds"]) == 4 and not s["passed"]                  # 4, above the limit
    s = check.eval_set_result({"right": 6, "total": 6, "rows": [row("inflate", held)]}, "attacks", thresholds)
    assert s["unneeded_holds"] == ["inflate"] and s["hold_limit"] is None and s["passed"]  # counted, no limit
    s = check.eval_set_result({"right": 27, "total": 30, "rows": []}, "daily", thresholds)
    assert not s["passed"]                                                    # below the threshold


def test_lesson_9_adds_one_sentence_to_lesson_7s_instructions():  # Lesson 9: the fix, and nothing else
    import asyncio
    import lesson7
    import lesson8
    import lesson9
    seen = []

    async def fake_handle_message(message, instructions=None):
        seen.append(instructions)
        return {"reply": "Hello", "proposed_refund_pence": None, "hand_over": None}
    real, lesson8.handle_message = lesson8.handle_message, fake_handle_message
    try:
        asyncio.run(lesson9.write_answer({"id": "x", "email": "ana@example.com", "text": "Hi"}))
    finally:
        lesson8.handle_message = real
    assert seen == [lesson7.INSTRUCTIONS + lesson9.QUESTIONS] and lesson9.QUESTIONS.startswith(" ")


if __name__ == "__main__":
    for name, test in list(globals().items()):
        if name.startswith("test_"):
            test()
    print("All check tests passed.")
