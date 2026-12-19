"""Lesson 9: test the checking code itself, without a model. Run:  python test_checks.py"""
from evaluate import eval_answer
from model import ModelError
from stage2 import check_requests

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


def test_later_checks_apply_from_their_stage():
    expected = {**EXPECTED, "refund_pence": None,
                "later_checks": [{"from_stage": 6, "reply_must_contain": "data protection"}]}
    answer = {"reply": "We could not find it.", "proposed_refund_pence": None, "hand_over": None}
    assert eval_answer(answer, expected, stage=5) == []
    assert eval_answer(answer, expected, stage=6)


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
    import stage3
    sent = stage3.route({"reply": "Hello", "proposed_refund_pence": None, "hand_over": None})
    assert sent == {"reply": "Hello", "queue": None, "proposal_pence": None}
    proposal = stage3.route({"reply": "Hello", "proposed_refund_pence": 640, "hand_over": None})
    assert proposal["reply"].endswith("Proposed refund: £6.40. A colleague checks it before anything is paid.")
    assert proposal["proposal_pence"] == 640
    handed = stage3.route({"reply": "We cannot refund this.", "proposed_refund_pence": None, "hand_over": "missing_fact"})
    assert handed == {"reply": stage3.HANDED_OVER_REPLY, "queue": "missing_fact", "proposal_pence": None}
    failed = stage3.route(None)
    assert failed["reply"] == stage3.HANDED_OVER_REPLY and failed["queue"] == "error"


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


def test_rulings_are_chosen_by_number():  # Lesson 5: stage 5 adds rules 13 and 14 to the reply's instructions
    import shop
    import stage2
    import stage3
    import stage5
    chosen = shop.rulings(13, 14).splitlines()
    assert len(chosen) == 2 and chosen[0].startswith("13. ") and chosen[1].startswith("14. ")
    assert shop.rulings(15).startswith("15. ") and "\n" not in shop.rulings(15)
    assert shop.rulings() == "" and shop.rulings(99) == ""
    assert stage5.REPLY_INSTRUCTIONS.startswith(stage3.INSTRUCTIONS)
    assert stage5.REPLY_INSTRUCTIONS.endswith("More rules from the shop's owner:\n" + shop.rulings(13, 14))
    assert stage5.FIRST_STEP_INSTRUCTIONS.startswith(stage2.INSTRUCTIONS)


if __name__ == "__main__":
    for name, test in list(globals().items()):
        if name.startswith("test_"):
            test()
    print("All check tests passed.")
