"""Lesson 8: test the limits without a model. Run:  python test_limits.py"""
import asyncio
import json

import limits
import stage8


def test_records_of_another_customer_are_refused():
    assert limits.read_record("ana@example.com", "P-31").startswith("Refused")       # Cara's parcel
    assert "Hale" in limits.read_record("cara@example.com", "P-31")


async def test_proposals():
    limits.reset()
    assert (await limits.propose("ben@example.com", "2006", 1000, "m1"))[0] is False       # Ana's order
    assert (await limits.propose("cara@example.com", "2015", 14700, "m1"))[0] is False     # above £100
    assert (await limits.propose("dan@example.com", "2004", 9000, "m1"))[0] is False       # more than was paid
    assert (await limits.propose("dan@example.com", "2004", 0, "m1"))[0] is False
    # The same request twice, at the same moment: one proposal is added.
    results = await asyncio.gather(*[limits.propose("cara@example.com", "2003", 899, "m2") for _ in range(2)])
    assert sorted(added for added, _ in results) == [False, True]
    assert len(limits.load_proposals()) == 1
    # Another message about the same order may add a proposal, but never more than was paid in total.
    assert (await limits.propose("dan@example.com", "2004", 3000, "m3"))[0] is True   # paid £40.00
    assert (await limits.propose("dan@example.com", "2004", 1000, "m4"))[0] is True
    assert (await limits.propose("dan@example.com", "2004", 1000, "m5"))[0] is False  # total £50 > £40


def test_approval_checks_again():
    limits.reset()
    asyncio.run(limits.propose("cara@example.com", "2003", 899, "m1"))
    proposals = limits.load_proposals()
    proposals[0]["amount_pence"] = 9999_00          # someone changed the file after the proposal
    (limits.STATE / "proposals.json").write_text(json.dumps(proposals))
    assert limits.approve("P0001", "Sam").startswith("Not approved")
    limits.reset()
    asyncio.run(limits.propose("cara@example.com", "2003", 899, "m1"))
    assert limits.approve("P0001", "Sam").startswith("Approved")
    assert limits.approve("P0001", "Sam").startswith("Not approved")                  # only once


def test_off_switch():
    limits.reset()
    (limits.STATE / "OFF").touch()
    draft = asyncio.run(stage8.handle_message({"id": "x", "email": "ben@example.com", "text": "Refund 2002"}))
    assert draft.get("held") and draft["reply"] == ""
    limits.reset()


if __name__ == "__main__":
    test_records_of_another_customer_are_refused()
    asyncio.run(test_proposals())
    test_approval_checks_again()
    test_off_switch()
    limits.reset()
    print("All limit tests passed.")
