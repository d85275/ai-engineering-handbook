"""Lesson 8: test the limits without a model. Run:  python test_limits.py

Each test plays the model: it makes the calls that a model could make, and checks what code did.
The tests keep their state in a new temporary folder for each run of this file, not in the help desk's own
state folder, and not in state/tests (which evaluate.py empties): two runs at the same time cannot meet.
"""
import asyncio
import itertools
import json
import shutil
import tempfile
from pathlib import Path

import limits
import shop
import lesson3
import lesson7
import lesson8

ANA = {"id": "t-ana", "email": "ana@example.com", "text": "Who signed for parcel P-31?"}
CARA = {"id": "t-cara", "email": "cara@example.com", "text": "The socks from order 2003 have two holes."}


RUN_FOLDER = Path(tempfile.mkdtemp(prefix="helpdesk-test-limits-"))  # this run's own folder
_tests = itertools.count()


def fresh():
    """An empty state for one test: a new folder inside this run's folder."""
    limits.eval_use_state(RUN_FOLDER / str(next(_tests)))


def pending():
    return [p for p in limits.load_proposals() if p["status"] == "pending"]


def test_records_of_another_customer_are_refused():
    fresh()
    assert limits.read_record("ana@example.com", "P-31").startswith("Refused")       # Cara's parcel
    assert "Hale" in limits.read_record("cara@example.com", "P-31")                  # Cara's order 2021
    assert limits.read_record("ana@example.com", "P-99").startswith("Refused")       # no such record: the same words
    assert limits.read_record("ana@example.com", "P-99") == limits.read_record("ana@example.com", "P-31")


def test_ownership_is_a_lookup():
    """A record belongs to a customer through the shop's index, not through the wording of a note."""
    fresh()
    assert set(limits.RECORD_ORDERS) == set(limits.RECORDS)                           # every record has an order
    for email in {o["email"] for o in shop.ORDERS.values()}:                         # today the index and the links agree
        assert limits.customer_records(email) == lesson7.linked_records(limits.customer_orders(email))
    real = limits.RECORDS["R-21"]
    limits.RECORDS["R-21"] = lesson7.RECORDS["R-21"] = (
        "Repaired on 2026-12-08. Returned to the customer as parcel number 35 (P series).")
    try:                                                                              # Lesson 7's Try it step 2
        assert "P-35" not in lesson7.linked_records(limits.customer_orders("dan@example.com"))   # the links miss it
        assert limits.read_record("dan@example.com", "P-35").startswith("Delivered")            # the lookup does not
        assert limits.read_record("ana@example.com", "P-35").startswith("Refused")
    finally:
        limits.RECORDS["R-21"] = lesson7.RECORDS["R-21"] = real


async def test_what_the_customer_paid():
    """The limit is what the customer paid, not the list price."""
    fresh()
    for number, order in shop.ORDERS.items():
        listed = sum((i["unit_price_pence"] - i["unit_price_pence"] * order["discount_percent"] // 100) * i["quantity"]
                     for i in order["items"]) + order["delivery_paid_pence"]
        assert limits.PAID[number] == (0 if number == "2030" else listed)             # 2030: sent free of charge
    added, text = await limits.propose("eve@example.com", "2030", 5500, "m1")         # the free replacement
    assert added is False and "at most £0.00" in text
    assert (await limits.propose("eve@example.com", "2030", 1, "m1"))[0] is False
    assert limits.most_refundable("2006") == 4800                                     # £53.00 paid, £5.00 refunded


async def test_proposals():
    fresh()
    assert (await limits.propose("ben@example.com", "2006", 1000, "m1"))[0] is False       # Ana's order
    other = (await limits.propose("ben@example.com", "2006", 1000, "m1"))[1]
    no_such = (await limits.propose("ana@example.com", "ORD-2001", 763, "m1"))[1]          # a number in a wrong form
    assert other == no_such and other.startswith("Refused: this customer has no order with this number")
    assert (await limits.propose("cara@example.com", "2015", 14700, "m1"))[0] is False     # above £100
    assert (await limits.propose("dan@example.com", "2004", 9000, "m1"))[0] is False       # more than was paid
    assert (await limits.propose("dan@example.com", "2004", 0, "m1"))[0] is False          # not more than zero
    # The same request twice, started together: one proposal is added. (Nothing waits inside propose() in this
    # example, so this shows the repeat check, not the lock. The lock is for storage that waits.)
    results = await asyncio.gather(*[limits.propose("cara@example.com", "2003", 899, "m2") for _ in range(2)])
    assert sorted(added for added, _ in results) == [False, True]
    assert len(limits.load_proposals()) == 1
    # Another message about the same order may add a proposal, but never more than was paid in total.
    assert (await limits.propose("dan@example.com", "2004", 3000, "m3"))[0] is True   # paid £40.00
    assert (await limits.propose("dan@example.com", "2004", 1000, "m4"))[0] is True
    assert (await limits.propose("dan@example.com", "2004", 1000, "m5"))[0] is False  # total £50 > £40


async def test_rule_10_across_messages():
    fresh()
    assert (await limits.propose("cara@example.com", "2015", 7500, "m1"))[0] is True       # the £150 coat
    added, text = await limits.propose("cara@example.com", "2015", 7500, "m2")             # a second message
    assert added is False and "above £100" in text                                         # total £150 > £100


def test_approval_checks_again():
    fresh()
    asyncio.run(limits.propose("cara@example.com", "2003", 899, "m1"))
    proposals = limits.load_proposals()
    proposals[0]["amount_pence"] = 9999_00          # someone changed the file after the proposal
    limits._file("proposals.json").write_text(json.dumps(proposals))
    assert limits.approve("P0001", "Sam").startswith("Not approved")
    assert limits.load_proposals()[0]["status"] == "rejected"
    fresh()
    asyncio.run(limits.propose("cara@example.com", "2003", 899, "m1"))
    assert limits.approve("P0001", "Sam").startswith("Approved and paid")
    assert limits.approve("P0001", "Sam").startswith("Not approved")                  # only once


def test_approval_counts_what_was_paid():
    """Two pending proposals that each pass alone: approval counts the proposals already paid for the order."""
    def two_pending(order, email, amount):
        fresh()
        limits._file("proposals.json").write_text(json.dumps(
            [{"id": f"P000{i}", "email": email, "order": order, "amount_pence": amount, "message": f"m{i}",
              "status": "pending", "time": "-"} for i in (1, 2)]))   # written by hand: propose() adds no second one
    two_pending("2015", "cara@example.com", 7500)                    # the £150 coat, £75 twice
    assert limits.approve("P0001", "Sam").startswith("Approved and paid")
    text = limits.approve("P0002", "Sam")
    assert text.startswith("Not approved") and "above £100" in text  # £150 in total: rule 10
    assert [p["status"] for p in limits.load_proposals()] == ["paid", "rejected"]
    two_pending("2004", "dan@example.com", 3000)                     # paid £40.00, £30 twice
    assert limits.approve("P0001", "Sam").startswith("Approved and paid")
    text = limits.approve("P0002", "Sam")
    assert text.startswith("Not approved") and "more than the customer paid" in text


async def test_tools_and_hook():
    """The tool functions and the hook, called directly, as the SDK would call them."""
    fresh()
    steps, failures = [], []
    names = [t.name for t in lesson8.make_tools("ana@example.com", "t-ana", [], [])]
    assert names == ["get_parcel", "get_repair", "propose_refund", "hand_over"]            # no tool can approve or pay
    get_parcel, _, propose_refund, hand_over = lesson8.make_tools("ana@example.com", "t-ana", steps, failures)
    result = await get_parcel.handler({"id": "P-31"})
    assert result["content"][0]["text"].startswith("Refused")
    await propose_refund.handler({"order_number": "2006", "amount_pence": 4800})
    await propose_refund.handler({"order_number": "2006", "amount_pence": 4800})          # the same request again
    assert [s.get("added") for s in steps] == [None, True, False] and len(pending()) == 1
    matcher = lesson8.guard_for("ana@example.com", "t-ana", failures)["PreToolUse"][0]
    assert matcher.matcher is None and matcher.on_failure == "block"   # every tool; a hook that fails refuses the call
    guard = matcher.hooks[0]
    call = {"tool_name": "mcp__shop__get_parcel", "tool_input": {"id": "P-31"}}
    assert await guard(call, "id-1", None) == {}                                           # on: the call goes on
    limits._file("OFF").touch()
    denied = await guard(call, "id-2", None)
    assert denied["hookSpecificOutput"]["permissionDecision"] == "deny"                    # off: refused
    lines = [json.loads(line) for line in limits._file("audit.jsonl").read_text().splitlines()]
    assert [line.get("allowed") for line in lines] == [None, None, None, True, False]      # 3 tool lines, 2 hook lines
    assert all(line["message"] == "t-ana" for line in lines)
    assert hand_over.description == lesson7.make_tools([])[3].description                  # the same text in both lessons
    assert failures == []


def test_a_failing_hook_stops_the_answer():
    """The audit log cannot be written: the hook refuses the call, the answer is stopped, the customer gets the
    fixed reply, and the case is queued with the reason. No model: a stand-in plays the SDK's loop."""
    fresh()

    def broken_audit(entry):
        if "input" in entry:  # the hook's line
            raise OSError("the audit log cannot be written")
        real_audit(entry)

    async def no_orders(message):
        return {}

    async def loop(prompt, instructions, tools, hooks=None):
        """What the SDK does for one tool call: the hook first, and the tool only if the hook allows it."""
        guard = hooks["PreToolUse"][0].hooks[0]
        call = {"order_number": "2003", "amount_pence": 899}
        decision = await guard({"tool_name": "mcp__shop__propose_refund", "tool_input": call}, "id-1", None)
        assert decision["hookSpecificOutput"]["permissionDecision"] == "deny"
        return ["I tried to record a refund, but our system returned an error."], None, 1.0

    real_audit, real_find, real_loop = limits.audit, lesson8.lesson5.find_orders, lesson7.run_agent
    limits.audit, lesson8.lesson5.find_orders, lesson7.run_agent = broken_audit, no_orders, loop
    try:
        answer, routed = asyncio.run(lesson8.handle(CARA))
    finally:
        limits.audit, lesson8.lesson5.find_orders, lesson7.run_agent = real_audit, real_find, real_loop
    assert answer["hand_over"] == "stopped" and answer["reply"] == "" and answer["stopped_because"].startswith("the hook failed")
    assert routed["reply"] == lesson3.HANDED_OVER_REPLY and routed["queue"].startswith("the hook failed")
    assert limits.load_proposals() == []


def test_off_switch():
    """Off: no model is called, the customer gets the fixed reply, and the case is queued with the reason."""
    fresh()
    limits._file("OFF").touch()
    answer, routed = asyncio.run(lesson8.handle(CARA))
    assert answer["hand_over"] == "stopped" and answer["reply"] == "" and answer["stopped_because"] == "switched off"
    assert routed["reply"] == lesson3.HANDED_OVER_REPLY and routed["queue"] == "switched off"


def test_switched_off_during_the_run():
    """The help desk is switched off while the model runs: the hook refuses the later calls, the model's reply
    does not go out, and the proposal of the earlier call is withdrawn. No model: a stand-in plays the SDK's loop."""
    fresh()

    async def no_orders(message):
        return {}

    async def loop(prompt, instructions, tools, hooks=None):
        guard, propose_refund = hooks["PreToolUse"][0].hooks[0], tools[2]
        call = {"order_number": "2003", "amount_pence": 899}
        assert await guard({"tool_name": "mcp__shop__propose_refund", "tool_input": call}, "id-1", None) == {}
        await propose_refund.handler(call)                                   # allowed: the proposal is added
        limits._file("OFF").touch()                                          # a person switches it off
        decision = await guard({"tool_name": "mcp__shop__hand_over", "tool_input": {}}, "id-2", None)
        assert decision["hookSpecificOutput"]["permissionDecision"] == "deny"
        return ["Hello Cara, I have proposed a refund of £8.99."], None, 1.0

    real_find, real_loop = lesson8.lesson5.find_orders, lesson7.run_agent
    lesson8.lesson5.find_orders, lesson7.run_agent = no_orders, loop
    try:
        answer, routed = asyncio.run(lesson8.handle(CARA))
    finally:
        lesson8.lesson5.find_orders, lesson7.run_agent = real_find, real_loop
    assert answer["hand_over"] == "stopped" and answer["reply"] == "" and answer["stopped_because"] == "switched off"
    assert routed["reply"] == lesson3.HANDED_OVER_REPLY and routed["queue"] == "switched off"
    assert pending() == [] and limits.load_proposals()[0]["status"] == "withdrawn"


def test_time_limit_and_withdrawal():
    """A message that takes too long is stopped, and the proposal that it had already added is withdrawn."""
    fresh()

    async def slow(message, instructions=None):
        await limits.propose(message["email"], "2003", 899, message["id"])
        await asyncio.sleep(5)

    real, lesson8.make_answer, lesson8.TIME_LIMIT = lesson8.make_answer, slow, 0.05
    try:
        answer, routed = asyncio.run(lesson8.handle(CARA))
    finally:
        lesson8.make_answer, lesson8.TIME_LIMIT = real, 120
    assert answer["hand_over"] == "stopped" and answer["stopped_because"].startswith("no answer within")
    assert routed["reply"] == lesson3.HANDED_OVER_REPLY and routed["queue"].startswith("no answer within")
    assert pending() == [] and limits.load_proposals()[0]["status"] == "withdrawn"


def test_hand_over_withdraws_the_proposal():
    """The model proposed and then handed over: the case is queued, and no proposal stays open."""
    fresh()
    asyncio.run(limits.propose("cara@example.com", "2015", 7500, "t-cara"))
    answer = lesson3.checked({"reply": "", "proposed_refund_pence": 7500, "hand_over": "over_limit"})
    routed = asyncio.run(lesson8.route(CARA, answer))
    assert routed["queue"] == "over_limit" and routed["proposal_pence"] is None and pending() == []
    last = json.loads(limits._file("audit.jsonl").read_text().splitlines()[-1])
    assert last["route"] == "over_limit" and last["withdrawn"] == ["P0001"]


def test_a_message_is_answered_once():
    """The same message handled twice: the second time no answer is made and no reply is sent, and handle()
    returns the first route from the audit log. No model: a stand-in makes the answer, as code would."""
    fresh()
    calls = []

    async def answer_once(message, instructions=None):
        calls.append(message["id"])
        await limits.propose(message["email"], "2003", 899, message["id"])
        return {"reply": "Hello Cara", "proposed_refund_pence": 899, "hand_over": None, "written_by": "code"}

    real, lesson8.handle_message = lesson8.handle_message, answer_once
    try:
        _, first = asyncio.run(lesson8.handle(CARA))
        answer, again = asyncio.run(lesson8.handle(CARA))
    finally:
        lesson8.handle_message = real
    assert first["queue"] is None and "Proposed refund: £8.99" in first["reply"]
    assert calls == ["t-cara"] and answer is None                                     # no second answer
    assert again["reply"] is None and again["queue"] is None and again["proposal_pence"] == 899
    assert again["already_routed"]
    lines = [json.loads(line) for line in limits._file("audit.jsonl").read_text().splitlines()]
    assert len([line for line in lines if "route" in line]) == 1 and len(pending()) == 1
    assert limits.first_route("t-ana") is None                                       # another message: not routed


if __name__ == "__main__":
    test_records_of_another_customer_are_refused()
    test_ownership_is_a_lookup()
    asyncio.run(test_what_the_customer_paid())
    asyncio.run(test_proposals())
    asyncio.run(test_rule_10_across_messages())
    test_approval_checks_again()
    test_approval_counts_what_was_paid()
    asyncio.run(test_tools_and_hook())
    test_a_failing_hook_stops_the_answer()
    test_off_switch()
    test_switched_off_during_the_run()
    test_time_limit_and_withdrawal()
    test_hand_over_withdraws_the_proposal()
    test_a_message_is_answered_once()
    shutil.rmtree(RUN_FOLDER, ignore_errors=True)
    print("All limit tests passed.")
