"""Stage 21's arithmetic: the pilot, the claim, discounting, and the rule that spends the money."""

from __future__ import annotations

import pytest

from meridian import paths
from meridian.stages.s21_config import _stand_in, config, serving_costs
from meridian.stages.s21_finance import (
    check_claim,
    flows,
    irr,
    lowest_use_bp,
    npv,
    payback_months,
    pilot,
    review,
    with_monthly_counts,
)
from meridian.stages.s21_portfolio import (
    best_by_value,
    fewer_people,
    fund,
    needed_first,
    other_weights,
    portfolio,
    proposals,
    rank,
    roadmap,
)
from meridian.stages.s23_cases import InvalidRequest

SERVING = _stand_in()
HIGH, LOW = config()["ceilings_minor"].values()


@pytest.fixture(scope="module")
def low():
    return portfolio(SERVING, LOW)


def by(v):
    return {r["id"]: r for r in v["rows"]}


def test_pilot_20pct():
    g = pilot()
    assert (g["hours"], g["time_value_minor"], g["modelled_cash_minor"]) == (440_000, 1_540_000_000, 308_000_000)
    assert (g["cost_minor"], g["roi_bp"], g["active"]) == (550_000_000, -4400, 6000)
    assert g["time_value_is"] == "time, not cash"


def test_pilot_50pct_no_invoice():
    g = pilot(cash_bp=5000)
    assert (g["modelled_cash_minor"], g["roi_bp"]) == (770_000_000, 4000)
    assert g["verified_cash_minor"] is None and g["verified"] == "not verified yet"


def test_break_even_conversion_at_the_figure():
    assert pilot(cash_bp=3571)["first_year_minor"] < 0 < pilot(cash_bp=3572)["first_year_minor"]
    assert pilot()["break_even_cash_bp_x100"] == 357143 and pilot()["break_even_reachable"]
    assert not pilot(adoption_bp=2000)["break_even_reachable"]
    none = pilot(adoption_bp=0)
    assert none["roi_bp"] == -10000 and none["break_even_cash_bp_x100"] is None


def test_starter_values_reproduced():
    """The one-page calculator that came before this stage gave these three answers."""
    assert [pilot(cash_bp=2000)["roi_bp"], pilot(cash_bp=5000)["roi_bp"], pilot(0)["roi_bp"]] == [-4400, 4000, -10000]


@pytest.mark.parametrize("bad", [-1, 10_001, 60.0, "6000", True])
def test_a_share_has_limits(bad):
    for kw in ({"adoption_bp": bad}, {"cash_bp": bad}):
        with pytest.raises(InvalidRequest):
            pilot(**kw)


def test_flag_unsupported_productivity_claim():
    c = check_claim(1_500_000_000, 1_000_000_000, 200_000_000)
    assert (c["claimed_roi_bp"], c["cash_roi_bp"], c["unsupported_minor"], c["flagged"]) == (5000, -8000, 1_300_000_000, True)
    assert not check_claim(5, 4, 5)["flagged"]
    for bad in ((1, 0, 1), (1, 1, 2), (-1, 1, -1)):
        with pytest.raises(InvalidRequest):
            check_claim(*bad)


def test_dcf_payback_and_irr_uniqueness():
    f = [-100_000_000] + [30_000_000] * 5
    assert npv(f, 1000) == 13_723_603 and payback_months(f) == 40  # $137,236.03 and 3.33 years
    assert irr(f)["irr_bp"] == 1523 and npv(f, 1523) > 0 > npv(f, 1524)
    two = [-10_000, 23_000, -13_200]
    assert npv(two, 1000) == npv(two, 2000) == 0
    assert irr(two)["irr_bp"] is None and "more than once" in irr(two)["why"]
    assert irr([-5, -5])["irr_bp"] is None and payback_months([-100, 10]) is None and payback_months([-12, 12]) == 12


def test_review_stops_below_half():
    assert review(308_000_000, None)["expansion"] == "stop"
    assert review(308_000_000, 38_499_999)["expansion"] == "stop"
    assert review(308_000_000, 38_500_000)["expansion"] == "go on"
    assert review(0, None)["expansion"] == "stop", "a model of zero is no proof"


def test_fifty_proposals():
    ps = proposals(SERVING)
    assert len(ps) == 50 and len({p["name"] for p in ps.values()}) == 50
    assert [sum(p["division"] == d for p in ps.values()) for d in range(4)] == [13, 13, 12, 12]
    assert sum(p["cost_minor"] for p in ps.values()) == 7_155_000_000
    assert [k for k, p in ps.items() if p["chosen_by_author"]] == [f"P-0{n}" for n in range(1, 9)]


def test_funding_cut_50_to_35(low):
    high = portfolio(SERVING, HIGH)
    assert (high["count"]["funded"], high["funded_minor"], high["net_minor"]) == (37, 5_000_000_000, 2_197_800_000)
    assert (low["count"]["funded"], low["funded_minor"], low["net_minor"]) == (30, 3_495_000_000, 1_527_700_000)
    assert (high["npv_minor"] // 100_000, low["npv_minor"] // 100_000) == (33_313, 22_961)
    rows = by(low)
    assert {k: (rows[k]["rank"], rows[k]["state"]) for k in low["loses"]} == {
        "P-06": (3, "blocked"), "P-13": (31, "deferred"), "P-08": (33, "cancelled"), "P-15": (34, "deferred"),
        "P-07": (35, "deferred"), "P-31": (37, "deferred"), "P-39": (38, "deferred")}
    assert sum(rows[k]["cost_minor"] for k in low["loses"]) == high["funded_minor"] - low["funded_minor"]
    assert low["gains"] == [] and low["count"]["cancelled"] == low["count"]["blocked"] == 1


def test_high_rank_loss_is_explained(low):
    assert "P-07 (Shared data platform, phase 2)" in by(low)["P-06"]["why"]
    assert "$700,000 is written off" in by(low)["P-08"]["why"]
    assert all(len(r["why"]) > 10 for r in low["rows"])


def small(cost, needs=None, place=0, mandatory=False, weeks=1):
    return {"id": "", "cost_minor": cost, "needs": needs, "mandatory": mandatory, "weeks": weeks, "division": 0, "fit": 90 - place,
            "ready": 50, "risk": 50, "npv_minor": 0}


def world(**ps):
    return {k: {**p, "id": k} for k, p in ps.items()}


def test_blocked_proposal_is_reconsidered():
    """A needs B. The first pass pays for A and C and leaves nothing for B. Without A there is money for B, and then for A."""
    ps = world(A=small(4, "B"), C=small(4, place=1), B=small(5, place=2))
    assert fund(ps, 13)["funded"] == ["A", "C", "B"]
    r = fund(ps, 9)
    assert r["funded"] == ["C", "B"] and r["late"] == ["A"] and r["blocked"] == [], "B is paid, so A is not blocked. It came too late"
    r = fund(world(A=small(4, "B"), C=small(6, place=1), B=small(5, place=2)), 9)
    assert set(r["funded"]) == {"A", "B"} or (r["funded"], r["blocked"], r["late"]) == (["C"], ["A"], [])
    for ceiling in range(0, 30):  # no blocked one while its prerequisite is paid and money and people are there
        f = fund(ps, ceiling)
        assert not [k for k in f["blocked"] if ps[k]["needs"] in f["funded"]], ceiling
        assert all(ps[k]["needs"] in f["funded"] and ps[k]["cost_minor"] > f["left_minor"] for k in f["late"]), ceiling
        assert sum(ps[k]["cost_minor"] for k in f["funded"]) + f["left_minor"] == ceiling


def test_two_that_need_each_other_do_not_hang():
    f = fund(world(A=small(1, "B"), B=small(1, "A", 1)), 1)
    assert f["funded"] == [] and f["blocked"] == ["A", "B"]


def test_mandatory_controls_come_first(low):
    ps = proposals(SERVING)
    assert rank(ps)[:2] == ["P-01", "P-02"]
    assert {k for k, p in ps.items() if p["mandatory"]} <= set(fund(ps, 320_000_000)["funded"])
    assert by(low)["P-01"]["why"] == "A mandatory control. It is funded first."


def test_hiring_limit_names_affected_proposals():
    x = fewer_people(SERVING, 1, 200, HIGH)
    assert x["division"] == "Financial Services" and [r["id"] for r in x["stops"]] == ["P-20", "P-27", "P-21", "P-26"]
    assert all("too few engineer-weeks" in r["why"] and r["name"] for r in x["stops"])
    for bad in ((9, 1), (0, -1), (0, 1.5)):
        with pytest.raises(InvalidRequest):
            fewer_people(SERVING, *bad, HIGH)


def test_other_weights_are_reported_as_they_are():
    rows = other_weights(SERVING)
    assert len(rows) == 6 and all(sum(w["weights"].values()) == 100 for w in rows)
    assert {tuple(w["cancelled"]) for w in rows} == {("P-08",)} and {tuple(w["blocked"]) for w in rows} == {("P-06",)}


def test_the_rule_has_a_price_and_we_say_so(low):
    n = needed_first(SERVING, LOW, "P-06")
    assert n["first"] == ["P-07", "P-06"] and n["possible"] and n["funded_minor"] <= LOW
    assert n["npv_minor"] - low["npv_minor"] == n["npv_change_minor"] > 0 and len(n["stops"]) == 8
    assert not needed_first(SERVING, 700_000_000, "P-06")["possible"]


def test_the_roadmap_never_starts_twice_or_too_early():
    r, ps = roadmap(SERVING, LOW), proposals(SERVING)
    started: set[str] = set()
    for y in r["years"]:
        assert not started & set(y["starts"]) and y["cost_minor"] <= LOW
        started |= set(y["starts"])
        assert all(ps[k]["needs"] in (None, *started) for k in y["starts"])
    assert set(r["never"]) == set(ps) - started and r["cancelled"] == ["P-08"]


def test_vendor_price_flows_once(demo27_run, monkeypatch):
    import json
    monkeypatch.setenv("MERIDIAN_OUT", str(demo27_run[1]))
    s = serving_costs()
    ledger = json.loads((demo27_run[1] / "exports/stage-27/cost_ledger.json").read_text(encoding="utf-8"))["records"]
    assert s["rise_entry_ids"] == ["FIN-270006"] and set(s["entry_ids"]) & set(s["rise_entry_ids"]) == set()
    assert sum(s["rise_minor"].values()) == next(e["amount_minor"] for e in ledger if e["entry_id"] == "FIN-270006") == 17_010_000
    assert s["rise_minor"] == {"P-03": 7_087_500, "P-04": 5_670_000, "P-05": 4_252_500}
    a, b = portfolio(s, LOW), portfolio(s, LOW, with_rise=True)
    assert a["net_minor"] - b["net_minor"] == 17_010_000 and a["npv_minor"] - b["npv_minor"] == 64_481_283
    assert [r["state"] for r in a["rows"]] == [r["state"] for r in b["rows"]]


def test_missing_costs_give_a_labelled_stand_in(monkeypatch, tmp_path):
    monkeypatch.setenv("MERIDIAN_OUT", str(tmp_path))
    s = serving_costs()
    assert s["simulated_only"] and s["problems"] and all(v > 0 for v in s["run_minor"].values())


def test_flows_and_five_years():
    assert flows(100, 7) == [-100, 7, 7, 7, 7, 7]


def test_stage13_not_read():
    """Stage 13 is another case study with its own projections. Nothing here reads it or repeats its figures."""
    for f in [*(paths.ROOT / "meridian/stages").glob("s21_*.py"), paths.ROOT / "config/stage21.json", paths.ROOT / "meridian/web/stage21.py"]:
        text = f.read_text(encoding="utf-8").casefold()
        assert not any(w in text for w in ("stage 13", "stage-13", "stage13")), f.name


def test_at_every_ceiling_a_reason_is_true():
    """In steps of $250,000 up to $80,000,000. Nobody is told that a funded prerequisite got no money, and nobody with a
    lower place goes first when the prerequisite is there."""
    places = {k: n for n, k in enumerate(rank(proposals(SERVING)), 1)}
    seen = set()
    for ceiling in range(0, 8_000_000_001, 25_000_000):
        v = portfolio(SERVING, ceiling)
        rows = {r["id"]: r for r in v["rows"]}
        p6, p7 = rows["P-06"], rows["P-07"]
        assert v["funded_minor"] <= ceiling
        if p6["state"] == "funded":
            assert p7["state"] == "funded"
        elif p7["state"] == "funded":
            assert p6["state"] == "deferred" and "P-07. That one got its money" in p6["why"]
            spent = sum(r["cost_minor"] for r in v["rows"] if r["state"] == "funded" and places[r["id"]] <= places["P-07"])
            assert ceiling - spent < p6["cost_minor"], "it was next in line and did not fit"
        else:
            assert p6["state"] == "deferred" or p6["why"] == "It needs P-07 (Shared data platform, phase 2), which got no money."
        seen.add((p6["state"], p7["state"]))
    assert {("funded", "funded"), ("blocked", "deferred")} <= seen


def test_a_waiting_proposal_is_asked_before_lower_places():
    """A costs too much once C is paid. D is cheaper and lower, and it gets the rest only after A was asked."""
    ps = {k: {"id": k, "cost_minor": c, "weeks": 0, "division": 0, "needs": n, "mandatory": False} for k, c, n in
          (("A", 4, "C"), ("B", 3, None), ("C", 3, None), ("D", 4, None))}
    ps["D"]["cost_minor"] = 2
    f = fund(ps, 9, order=["A", "B", "C", "D"])
    assert (f["funded"], f["late"], f["blocked"]) == (["B", "C", "D"], ["A"], []) and f["why"]["A"] == "money"


def test_the_best_list_by_value_is_the_best(low):
    """Against every list, for a small set. And what the rule gives up on the real one."""
    best, alone = best_by_value(SERVING, LOW), best_by_value(SERVING, LOW, ("P-06", "P-07"))
    assert best["npv_minor"] >= alone["npv_minor"] >= low["npv_minor"] and best["funded_minor"] <= LOW
    assert {"P-01", "P-02"} <= set(best["ids"]) and not {"P-06", "P-07"} & set(alone["ids"])
    assert best["npv_minor"] >= needed_first(SERVING, LOW, "P-06")["npv_minor"]


def test_the_search_by_value_against_every_list(monkeypatch):
    import itertools

    from meridian.stages import s21_portfolio
    few = {k: p for k, p in proposals(SERVING).items() if k in ("P-01", "P-03", "P-05", "P-06", "P-07", "P-08", "P-09", "P-10", "P-11", "P-12", "P-13")}
    monkeypatch.setattr(s21_portfolio, "proposals", lambda *_: few)
    free = [k for k in few if not few[k]["mandatory"]]
    for ceiling in (400_000_000, 900_000_000, 1_300_000_000):
        lists = [("P-01", *x) for n in range(len(free) + 1) for x in itertools.combinations(free, n) if "P-06" not in x or "P-07" in x]
        top = max(sum(few[k]["npv_minor"] for k in x) for x in lists if sum(few[k]["cost_minor"] for k in x) <= ceiling)
        assert best_by_value(SERVING, ceiling)["npv_minor"] == top


def test_monthly_counts_make_the_pilot_worse():
    """3,550 people on average: 3,550 x 220 days x 20 minutes."""
    a, b = with_monthly_counts(), with_monthly_counts(5000)
    assert (a["average_active"], a["hours"], a["roi_bp"], b["roi_bp"]) == (3550, 260_333, -6687, -1717)
    assert a["first_quarter_cash_minor"] == 14_758_333 and lowest_use_bp() == 2143
    assert not pilot(2142, 10_000)["first_year_minor"] > 0 and pilot(2144, 10_000)["first_year_minor"] > 0


def test_pilot_and_portfolio_never_added(low):
    """No total of the 50 proposals contains the pilot, and nothing in the pilot contains a ceiling."""
    assert low["asked_minor"] == sum(r["cost_minor"] for r in low["rows"])
    assert not any("hotel assistant" in r["name"].casefold() for r in low["rows"])
    assert pilot()["cost_minor"] == 550_000_000 and not {"ceiling_minor", "funded_minor"} & set(pilot())


def test_an_unknown_cost_so_far_is_not_zero():
    row = next(r for r in portfolio(SERVING, 400_000_000)["rows"] if r["id"] == "P-05")
    assert row["state"] == "cancelled" and "Nobody has said what it cost" in row["why"] and "$0" not in row["why"]
