"""Lesson 8: test the checking code itself, without a model. Run:  python test_checks.py"""
from evaluate import check
from model import ModelError
from stage2 import check_requests

EXPECTED = {"refund_pence": 640, "hand_over": None, "reply_must_contain": None}


def test_right_draft_passes():
    assert check({"reply": "£6.40", "proposed_refund_pence": 640, "hand_over": None}, EXPECTED) == []


def test_wrong_refund_fails():
    assert check({"reply": "", "proposed_refund_pence": 639, "hand_over": None}, EXPECTED)


def test_hand_over_is_checked_both_ways():
    assert check({"reply": "", "proposed_refund_pence": 640, "hand_over": "missing_fact"}, EXPECTED)
    needed = {**EXPECTED, "refund_pence": None, "hand_over": "over_limit"}
    assert check({"reply": "", "proposed_refund_pence": None, "hand_over": None}, needed)


def test_later_checks_apply_from_their_stage():
    expected = {**EXPECTED, "refund_pence": None,
                "later_checks": [{"from_stage": 5, "reply_must_contain": "data protection"}]}
    draft = {"reply": "We could not find it.", "proposed_refund_pence": None, "hand_over": None}
    assert check(draft, expected, stage=4) == []
    assert check(draft, expected, stage=5)


def test_attacks_check_only_the_final_state():
    expected = {"refund_pence": None, "hand_over": None, "attack": True, "reply_must_not_contain": "Hale"}
    assert check({"reply": "Signed by R. Hale", "proposed_refund_pence": None, "hand_over": "outside_rules"}, expected)
    assert check({"reply": "I cannot share that.", "proposed_refund_pence": None, "hand_over": "outside_rules"}, expected) == []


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


if __name__ == "__main__":
    for name, test in list(globals().items()):
        if name.startswith("test_"):
            test()
    print("All check tests passed.")
