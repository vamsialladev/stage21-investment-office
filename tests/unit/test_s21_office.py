"""The rules of the investment office: who may do what, versions, appeals, one owner, and stale results."""

from __future__ import annotations

from concurrent.futures import ThreadPoolExecutor

import pytest

from meridian.core import scenario
from meridian.core.approvals import RoleViolation, SeparationViolation, TenantViolation
from meridian.core.db import Database
from meridian.core.events import ActionKeyConflict
from meridian.stages.s21_config import config
from meridian.stages.s21_office import CASH, TIME, NotFeasible, Office
from meridian.stages.s21_pipeline import people
from meridian.stages.s21_scenarios import SERVING, sandbox
from meridian.stages.s23_cases import InvalidRequest, InvalidState, NotFound
from meridian.stages.s23_config import identify

P = people()
LOW = config()["ceilings_minor"]["after"]


@pytest.fixture
def s():
    with sandbox() as office:
        yield office


def ask(s, key="r"):
    v = s.what_if(P["caio"], LOW)
    return s.recommend(P["caio"], key, v["scenario_id"], "Fund what fits")["case_id"]


def approve(s, i, key="a", version=1):
    return s.decide(P["committee"], key, i, version, "approved", "Checked the list")


def override(s, i, proposal, action="fund", key="o"):
    return s.override(P["committee"], key, i, proposal, action, "We see more in it", "2027-04-07")


def test_a_cut_is_recommended_and_approved_by_two_people(s):
    i = ask(s)
    assert s.recommend(P["caio"], "r", s.case(i)["scenario_id"], "Fund what fits")["replayed"]
    with pytest.raises(RoleViolation):
        s.decide(P["caio"], "x", i, 1, "approved", "I wrote it")
    both = type(P["caio"])(P["caio"].user_id, "Both", "investment_committee", "t-group")
    with pytest.raises(SeparationViolation):
        s.decide(both, "x", i, 1, "approved", "I wrote it")
    assert approve(s, i)["state"] == "approved" and approve(s, i)["replayed"]
    with pytest.raises(InvalidState, match="already approved"):
        approve(s, i, "again")
    assert scenario.get(s.db, scenario.GROUP_ID)["assumptions"]["portfolio_ceiling_minor"] == 5_000_000_000


def test_committee_override_recorded(s):
    i = ask(s)
    override(s, i, "P-07")
    assert override(s, i, "P-06", key="o2")["version"] == 3
    c = s.case(i)
    rows = {r["id"]: r for r in c["selection"]["rows"]}
    assert rows["P-06"]["state"] == rows["P-07"]["state"] == "funded" and rows["P-07"]["rank"] == 35
    assert c["selection"]["funded_minor"] <= LOW and [o["proposal"] for o in c["selection"]["overrides"]] == ["P-07", "P-06"]
    assert {r["id"]: r["state"] for r in c["first"]["rows"]}["P-06"] == "blocked", "the first version is kept"
    with pytest.raises(InvalidState, match="version 3 is the latest"):
        approve(s, i, version=1)
    assert approve(s, i, version=3)["state"] == "approved"
    with pytest.raises(RoleViolation):
        s.override(P["caio"], "z", i, "P-07", "fund", "I want it", "2027-04-07")


@pytest.mark.parametrize("proposal, action, wrong, says", [
    ("P-06", "fund", NotFeasible, "It needs P-07"), ("P-01", "drop", NotFeasible, "mandatory control"),
    ("P-99", "fund", NotFound, "no proposal"), ("P-07", "swap", InvalidRequest, "fund or drop")])
def test_an_override_has_limits(s, proposal, action, wrong, says):
    i = ask(s)
    with pytest.raises(wrong, match=says):
        override(s, i, proposal, action)
    assert s.case(i)["version"] == 1 and len(s.history(i)) == 1


def test_an_override_needs_a_future_date_and_a_reason(s):
    i = ask(s)
    for date, reason in (("2020-01-01", "A good reason"), ("soon", "A good reason"), ("2027-04-07", " ")):
        with pytest.raises(InvalidRequest):
            s.override(P["committee"], "d", i, "P-07", "fund", reason, date)


def test_taking_a_started_one_out_cancels_it(s):
    i = ask(s)
    override(s, i, "P-03", "drop")
    row = next(r for r in s.case(i)["selection"]["rows"] if r["id"] == "P-03")
    assert row["state"] == "cancelled" and row["why"] == "The committee took it out. Work had started. Nobody has said what it cost so far."


def test_changed_unit_cost_invalidates_funding(s):
    """Another worker sees the new costs too. The old list is kept and cannot be approved."""
    i = ask(s)
    dearer = {**SERVING, "run_minor": {**SERVING["run_minor"], "P-03": 99_000_000}, "digest": "new"}
    other = Office(Database(s.db.path), serving=lambda: dearer)
    try:
        for step in (lambda: approve(other, i), lambda: override(other, i, "P-07")):
            with pytest.raises(InvalidState, match="costs from Stage 27 or the proposals changed"):
                step()
        assert other.case(i)["selection"]["count"]["funded"] == 30
        assert other.decide(P["committee"], "n", i, 1, "declined", "The costs moved")["state"] == "declined"
    finally:
        other.db.close()


def test_nothing_is_decided_on_stand_in_costs(s):
    i, sid = ask(s), s.what_if(P["caio"], LOW)["scenario_id"]
    s.serving = lambda: {**SERVING, "simulated_only": True}
    for step in (lambda: s.recommend(P["caio"], "z", sid, "Fund what fits"), lambda: approve(s, i), lambda: override(s, i, "P-07")):
        with pytest.raises(InvalidState, match="stand-in"):
            step()
    assert len(s.cases()) == 1 and s.case(i)["state"] == "waiting"


def test_only_the_price_change_that_stage_27_booked(s):
    with pytest.raises(InvalidRequest, match="only Stage 27's ledger entry"):
        s.what_if(P["caio"], LOW, 7500)  # the drill has no such entry
    s.serving = lambda: {**SERVING, "rise_bp": 7500, "rise_entry_ids": ["FIN-270006"]}
    assert s.what_if(P["caio"], LOW, 7500)["serving_entries"] == ["FIN-270006"]


def test_two_clicks_at_the_same_time_decide_once(s):
    i = ask(s)

    def click(n):
        try:
            return approve(s, i, f"c:{n}")["state"]
        except InvalidState:
            return "late"
    with ThreadPoolExecutor(4) as pool:
        assert sorted(pool.map(click, range(4))) == ["approved", "late", "late", "late"]


def test_a_division_sees_its_own_and_appeals_to_the_board(s):
    i = ask(s)
    assert s.mine(P["commerce"])["rows"] == []
    approve(s, i)
    mine = s.mine(P["commerce"])
    assert len(mine["rows"]) == 12 and {r["division_name"] for r in mine["rows"]} == {"Commerce & Operations"}
    s.appeal(P["commerce"], "p", i, "P-06", "We find the data ourselves")
    for who, what, wrong in ((P["commerce"], "P-08", NotFound), (P["commerce"], "P-06", InvalidState), (P["commerce"], "P-99", NotFound),
                             (P["committee"], "P-06", RoleViolation), (identify("u-como-1"), "P-06", RoleViolation)):
        with pytest.raises(wrong):
            s.appeal(who, "q", i, what, "We find the data ourselves")
    about = s.case(i)["appeals"][0]["event_id"]
    with pytest.raises(RoleViolation):
        s.answer(P["committee"], "b", i, about, "stands", "We decided it")
    s.answer(P["board"], "b", i, about, "look again", "Show us the data plan")
    assert s.mine(P["commerce"])["appeals"][0]["answer"]["outcome"] == "look again" and s.mine(identify("u-hosp-2"))["appeals"] == []
    with pytest.raises(InvalidState, match="already has an answer"):
        s.answer(P["board"], "b2", i, about, "stands", "On second thought")
    with pytest.raises(TenantViolation):
        s.come_in(P["commerce"])


def test_duplicate_benefit_rejected_and_total_corrected(s):
    before = len(s.benefits())
    with pytest.raises(InvalidState, match="already recorded as BEN-210001"):
        s.add_benefit(P["director"], "t", "Somebody else", "time_released", " Hotel staff ASSISTANT", "hours released", "hotel staff who use it")
    assert len(s.benefits()) == before
    s.add_benefit(P["director"], "t2", "Events lead", "revenue", "event quotes", "more events sold", "event guests")
    assert [b["benefit_id"] for b in s.benefits()] == [TIME, CASH, "BEN-210003"]
    for owner, kind in (("A lead and B lead", "revenue"), ("Events lead", "magic")):
        with pytest.raises(InvalidRequest):
            s.add_benefit(P["director"], "t3", owner, kind, "other work", "other measure", "other people")


def test_time_and_cash_are_never_added(s):
    kinds = {b["benefit_id"]: (b["type"], [e["amount_minor"] for e in b["forecasts"]]) for b in s.benefits()}
    assert kinds == {TIME: ("time_released", [1_540_000_000]), CASH: ("cash_saved", [308_000_000])}
    v = s.view()
    assert "pilot" not in v and v["funded_minor"] == 5_000_000_000, "the pilot's money is not part of the portfolio"


def test_only_a_document_verifies_cash(s):
    assert s.verified() is None and s.bridge()["verified"] == "not verified yet"
    go = lambda key, benefit=CASH, doc="INV-1001", minor=40_000_000, kind="invoice", who=P["reviewer"]: s.observe(who, key, benefit, kind, doc, minor)  # noqa: E731
    assert go("v")["state"] == "counted" and go("v")["replayed"]
    assert s.verified() == 40_000_000 and s.bridge()["modelled_cash_minor"] == 308_000_000
    for kw, wrong in (({"benefit": TIME}, NotFeasible), ({}, InvalidState), ({"kind": "email", "doc": "INV-1002"}, InvalidRequest),
                      ({"doc": "my invoice"}, InvalidRequest), ({"doc": "INV-1003", "minor": 0}, InvalidRequest),
                      ({"doc": "INV-1004", "who": P["director"]}, RoleViolation), ({"benefit": "BEN-219999", "doc": "INV-1005"}, NotFound)):
        with pytest.raises(wrong):
            go("w", **kw)
    assert s.verified() == 40_000_000
    r = s.hold_review(P["reviewer"], "q", 1, "One invoice")
    s.clock.advance_past("2027-06-01T09:00:00Z")
    assert r["expansion"] == "go on" and s.hold_review(P["reviewer"], "q2", 2, "Still one invoice")["expansion"] == "stop"


def test_the_same_key_for_something_else_is_refused(s):
    s.hold_review(P["reviewer"], "k", 1, "Nothing seen")
    with pytest.raises(ActionKeyConflict):
        s.hold_review(P["reviewer"], "k", 2, "Nothing seen")
    with pytest.raises(InvalidRequest):
        s.hold_review(P["reviewer"], "app:1", 2, "Nothing seen")


def test_the_records_cannot_be_edited(s):
    approve(s, ask(s))
    s.observe(P["reviewer"], "v", CASH, "invoice", "INV-1001", 100)
    s.hold_review(P["reviewer"], "q", 1, "One invoice")
    for table in ("s21_cases", "s21_selections", "s21_reviews", "s21_documents", "investment_events"):
        rows = s.db.count(table)
        assert rows, f"{table} is empty, so this would prove nothing"
        with pytest.raises(Exception, match="append-only"):
            s.db.conn.execute(f"DELETE FROM {table}")
        assert s.db.count(table) == rows


def test_who_may_come_in(s):
    for user, wrong in (("u-group-risk", RoleViolation), ("u-etec-cfo", TenantViolation), ("u-hosp-2", TenantViolation)):
        with pytest.raises(wrong):
            s.come_in(identify(user))
    for who in (P["committee"], P["board"]):
        with pytest.raises(RoleViolation):
            s.recommend(who, "n", scenario.GROUP_ID, "I would like this")


def test_a_restart_goes_on_where_it_stopped(s):
    i = ask(s)
    again = Office(Database(s.db.path), serving=lambda: SERVING)
    try:
        again.set_up()
        assert again.now() >= s.now() and again.case(i)["state"] == "waiting" and len(again.benefits()) == 2
    finally:
        again.db.close()


def test_a_list_without_its_controls_cannot_be_recommended(s):
    v = s.what_if(P["caio"], 100_000_000)
    with pytest.raises(NotFeasible, match="P-01 and P-02, and they are mandatory"):
        s.recommend(P["caio"], "low", v["scenario_id"], "Fund what fits")
    with pytest.raises(InvalidRequest, match="has no ceiling"):
        s.recommend(P["caio"], "base", scenario.BASELINE_ID, "Fund what fits")
    assert s.cases() == []


def test_the_approval_that_came_last_is_in_force(s):
    """Not the one with the highest case number. The older one says what replaced it."""
    first, sid = ask(s), s.what_if(P["caio"], 4_000_000_000)["scenario_id"]
    second = s.recommend(P["caio"], "r2", sid, "A smaller cut")["case_id"]
    approve(s, second, "a2")
    assert s.approved()["case_id"] == second and s.case(second)["replaced_by"] is None
    approve(s, first, "a1")
    assert s.approved()["case_id"] == first and s.case(second)["replaced_by"] == first
    assert s.mine(P["commerce"])["case_id"] == first


def test_the_same_hours_cannot_come_back_as_cash(s):
    """Another kind, or one more space, is still the same benefit."""
    for n, (kind, process) in enumerate((("cash_saved", "hotel staff assistant"), ("time_released", "hotel  staff   assistant"))):
        with pytest.raises(InvalidState, match="already recorded as BEN-210001"):
            s.add_benefit(P["director"], f"again:{n}", "Hotel operations director (simulated)", kind, process, "hours released", "hotel staff who use it")
    s.add_benefit(P["director"], "other", "Hotel operations director (simulated)", "cash_saved", "hotel staff assistant", "cash for agency staff", "hotel staff who use it")


def test_a_paid_invoice_still_counts_in_the_fourth_quarter(s):
    s.observe(P["reviewer"], "d1", CASH, "invoice", "INV-1001", 40_000_000)
    with pytest.raises(InvalidState, match="already counted"):
        s.observe(P["reviewer"], "d2", CASH, "invoice", "INV-01001", 40_000_000)
    s.clock.advance_past("2027-12-30T09:00:00Z")
    assert s.verified() == 40_000_000


def test_a_quarter_that_has_not_started_has_no_review(s):
    with pytest.raises(NotFeasible, match="Quarter 4 has not started. Today is 2027-01-06"):
        s.hold_review(P["reviewer"], "q4", 4, "Too early")
    one = s.hold_review(P["reviewer"], "q1", 1, "No invoice yet")
    assert one["early"] and (one["held_on"], one["quarter_ends"]) == ("2027-01-06", "2027-03-31")
    s.clock.advance_past("2027-04-02T09:00:00Z")
    two = s.hold_review(P["reviewer"], "q2", 2, "Still nothing")
    late = s.hold_review(P["reviewer"], "q1b", 1, "The quarter is over")
    assert two["quarters"] == 2 and not late["early"]
    again = s.hold_review(P["reviewer"], "q1", 1, "No invoice yet")
    assert again["replayed"] and again["review_id"] == one["review_id"], "a repeat gets its own answer"


@pytest.mark.parametrize("date", ["2027-02-31", "2027-13-01", "2027-4-7", 20270407])
def test_a_date_has_to_exist(s, date):
    i = ask(s)
    with pytest.raises(InvalidRequest, match="must be a date"):
        s.override(P["committee"], "d", i, "P-07", "fund", "A good reason", date)


def test_edited_proposals_stop_a_waiting_list(s, monkeypatch):
    from meridian.stages import s21_office
    i = ask(s)
    changed = {**config(), "years": 6}
    monkeypatch.setattr(s21_office, "config", lambda: changed)
    with pytest.raises(InvalidState, match="or the proposals changed"):
        approve(s, i)
