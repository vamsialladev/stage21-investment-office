"""The whole Stage 21 run, its scenarios, its API, its snapshot and its documents."""

from __future__ import annotations

import http.client
import json
import shutil

import pytest
from helpers import copy_db, running

from meridian.core import exports
from meridian.stages import s21_docs, s21_pipeline, s23_pipeline
from meridian.stages.s21_config import DISCLOSURE
from meridian.web import server, snapshot

API = "/api/v1/stage21"
CAIO, CFO, DIRECTOR, REVIEWER, BOARD = "u-group-caio", "u-group-invest", "u-group-program", "u-group-benefits", "u-group-board"
COMMERCE, HOTELS = "u-como-2", "u-hosp-2"


@pytest.fixture
def out(demo21_run, monkeypatch):
    monkeypatch.setenv("MERIDIAN_OUT", str(demo21_run[1]))
    return demo21_run


def test_the_story_from_a_ranking_to_an_appeal(demo21_run):
    r = demo21_run[0]
    assert (r["before"]["count"]["funded"], r["after"]["count"]["funded"]) == (37, 30)
    assert "it needs investment_committee" in r["cut"]["own_approval"] and "It needs P-07" in r["cut"]["forecasting_alone"]
    assert r["appeal"]["proposal"] == "P-06" and r["appeal"]["answer"]["outcome"] == "stands"
    assert "already recorded as BEN-210001" in r["duplicate_benefit"]
    assert r["review"]["expansion"] == "stop" and r["review"]["verified_minor"] is None
    assert not r["serving"]["simulated_only"] and r["price_rise"]["entry_ids"] == ["FIN-270006"]


def test_scenarios_01_02_03(demo21_run):
    s = demo21_run[0]["scenarios"]
    assert (s["passed"], s["total"]) == (3, 3), [r["differences"] for r in s["results"]]
    assert all(r["baseline_unchanged"] for r in s["results"])


def test_a_second_run_on_the_same_database_is_refused(out, tmp_path):
    db = copy_db(out[2], tmp_path / "x.db")
    for again in (s21_pipeline.demo, s21_pipeline.fresh):
        with pytest.raises(RuntimeError, match="already run"):
            again(db)


@pytest.mark.parametrize("stage", (23, 27, 28))
def test_without_an_earlier_stage_nothing_runs(demo27_run, tmp_path, monkeypatch, stage):
    for n in {23, 27, 28} - {stage}:
        shutil.copytree(demo27_run[1] / f"exports/stage-{n}", tmp_path / f"exports/stage-{n}")
    monkeypatch.setenv("MERIDIAN_OUT", str(tmp_path))
    with pytest.raises(RuntimeError, match="no costs or counts"):
        s21_pipeline.demo(copy_db(demo27_run[2], tmp_path / "x.db"))
    assert not (tmp_path / "exports/stage-21").exists()


def test_snapshot_is_clean_and_read_only(out):
    files = snapshot.build_21(out[2])
    assert snapshot.scan(files) == [] and "<form" not in "".join(files.values())
    assert "30 of 50" in files["case-CASE-210001.html"] and "37 of 50" in files["index.html"]
    assert "is number 3 on the list and still loses" in files["cut.html"]
    assert "Not verified yet" in files["pilot.html"] and "Housekeeping" in files["adoption.html"]


def test_the_documents_match_the_results(out):
    for name, text in s21_docs.build().items():
        assert DISCLOSURE in text
        assert (s21_docs.FOLDER / name).read_text(encoding="utf-8") == text, f"run the docs command: {name}"


def test_the_walkthrough_can_start_on_an_empty_database(tmp_path):
    """`demo --fresh`, then `serve`. It used to say "No data yet"."""
    db, user, first = tmp_path / "new.db", "u-group-caio", "/investment"
    store = s23_pipeline.open_store(db)
    assert not server.has_data(store)
    store.close()
    s21_pipeline.fresh(db)
    with running(db) as srv:
        assert server.has_data(srv.RequestHandlerClass.app.db)
        if first:
            c = http.client.HTTPConnection("127.0.0.1", srv.server_address[1], timeout=20)
            for path, wanted in ((first, (200,)), ("/", (200, 303, 403, 404))):
                c.request("GET", path, headers={"Cookie": f"persona={user}"})
                r = c.getresponse()
                r.read()
                assert r.status in wanted, path


@pytest.fixture
def ask(demo21_run, demo27_run, tmp_path, monkeypatch):
    monkeypatch.setenv("MERIDIAN_OUT", str(demo21_run[1]))
    db = copy_db(demo27_run[2], tmp_path / "api.db")
    s21_pipeline.fresh(db)
    with running(db) as srv:
        def go(method, path, user, body=None):
            c = http.client.HTTPConnection("127.0.0.1", srv.server_address[1], timeout=20)
            headers = {"X-Meridian-User": user, **({"Content-Type": "application/json"} if body is not None else {})}
            c.request(method, API + path, json.dumps(body) if body is not None else None, headers)
            r = c.getresponse()
            found = (r.status, json.loads(r.read()))
            c.close()
            return found
        yield go


CUT = {"changes": {"portfolio_ceiling_minor": 3_500_000_000, "vendor_price_change_bp": 0}}
YES = {"action_key": "a:2", "version": 1, "outcome": "approved", "reason": "Checked the list"}


def recommend(ask, key="a:1"):
    sid = ask("POST", "/scenarios", CAIO, CUT)[1]["scenario_id"]
    return ask("POST", "/recommendations", CAIO, {"action_key": key, "scenario_id": sid, "reason": "Fund what fits"})


def test_the_api_follows_the_rules(ask):
    assert ask("GET", "/portfolio", CAIO)[1]["count"]["funded"] == 37
    status, made = recommend(ask)
    assert status == 201 and recommend(ask)[0] == 200
    i = made["case_id"]
    assert ask("POST", f"/decisions/{i}", CAIO, YES)[0] == 403
    change = {"action_key": "a:3", "proposal": "P-07", "action": "fund", "reason": "Everything needs it", "review_date": "2027-04-07"}
    assert ask("POST", f"/decisions/{i}/override", CFO, {**change, "proposal": "P-06"})[0] == 409
    assert ask("POST", f"/decisions/{i}/override", CFO, change)[1]["version"] == 2
    late = ask("POST", f"/decisions/{i}", CFO, YES)
    assert late[0] == 409 and "version 2 is the latest" in late[1]["error"]["message"]
    assert ask("POST", f"/decisions/{i}", CFO, {**YES, "action_key": "a:4", "version": 2})[1]["state"] == "approved"
    row = {r["id"]: r for r in ask("GET", f"/cases/{i}", BOARD)[1]["selection"]["rows"]}
    assert row["P-07"]["state"] == "funded" and row["P-07"]["rank"] == 35


def test_a_division_reaches_its_own_proposals_only(ask):
    i = recommend(ask)[1]["case_id"]
    ask("POST", f"/decisions/{i}", CFO, YES)
    mine = ask("GET", "/mine", COMMERCE)[1]
    assert {r["division_name"] for r in mine["rows"]} == {"Commerce & Operations"} and len(mine["rows"]) == 12
    for path in ("/portfolio", "/pilot", "/benefits", "/cases", f"/cases/{i}", "/export", "/people"):
        assert ask("GET", path, COMMERCE)[0] == 403, path
    say = {"action_key": "s:1", "proposal": "P-06", "text": "We find the data ourselves"}
    assert ask("POST", f"/decisions/{i}/appeal", HOTELS, say)[0] == 404, "another division's proposal is not there"
    assert ask("POST", f"/decisions/{i}/appeal", COMMERCE, say)[0] == 201
    assert ask("GET", "/mine", HOTELS)[1]["appeals"] == []


def test_a_document_and_a_review(ask):
    doc = {"action_key": "d:1", "benefit_id": "BEN-210002", "kind": "invoice", "document": "INV-1001", "amount_minor": 21_000_000.0}
    assert ask("POST", "/observations", DIRECTOR, doc)[0] == 403
    assert ask("POST", "/observations", REVIEWER, doc)[0] == 201 and ask("POST", "/observations", REVIEWER, doc)[0] == 200
    assert ask("POST", "/observations", REVIEWER, {**doc, "action_key": "d:2"})[0] == 409
    r = ask("POST", "/reviews", REVIEWER, {"action_key": "d:3", "quarter": 1, "note": "One invoice"})[1]
    assert (r["expansion"], r["verified_minor"]) == ("stop", 21_000_000)
    assert ask("GET", "/pilot", CFO)[1]["bridge"]["modelled_cash_minor"] == 308_000_000


def test_invalid_input_and_failed_dependency(ask, tmp_path, monkeypatch):
    for bad in ({}, {"changes": 3}, {"changes": {"portfolio_ceiling_minor": 1}}, {"changes": {**CUT["changes"], "extra": 1}},
                *({"changes": {**CUT["changes"], "portfolio_ceiling_minor": v}} for v in (-1, 0.5, "5", True, float("inf"), float("nan"), 10**15))):
        assert ask("POST", "/scenarios", CAIO, bad)[0] == 400, bad
    good = {"action_key": "b:1", "owner": "Events lead", "type": "revenue", "process": "event quotes", "metric": "events", "population": "guests"}
    for bad in ({**good, "owner": 5}, {**good, "type": "magic"}, {k: v for k, v in good.items() if k != "metric"}, {**good, "process": "x" * 700}):
        assert ask("POST", "/benefits", DIRECTOR, bad)[0] == 400, bad
    for path in ("/portfolio?scenario=SCN-FY27-V00000000", "/cases/CASE-219999", "/nothing"):
        assert ask("GET", path, CAIO)[0] == 404, path
    for path in ("/pilot?cash_bp=-1", "/pilot?cash_bp=1e3", "/people?division=9", "/people?engineer_weeks=x"):
        assert ask("GET", path, CAIO)[0] == 400, path
    assert ask("GET", "/portfolio", "nobody")[0] == 401 and ask("GET", "/export", CAIO)[0] == 200
    i = recommend(ask)[1]["case_id"]
    monkeypatch.setenv("MERIDIAN_OUT", str(tmp_path / "empty"))
    assert ask("GET", "/export", CAIO)[0] == 404 and ask("GET", "/portfolio", CAIO)[1]["serving_simulated_only"]
    stale = ask("POST", f"/decisions/{i}", CFO, YES)
    assert stale[0] == 409 and "stand-in" in stale[1]["error"]["message"]
    assert recommend(ask, "a:9")[0] == 409


def test_an_old_export_is_not_handed_out(ask, monkeypatch):
    """The costs moved after the export was written. 409, and not the old list."""
    from meridian.stages.s21_office import Office
    monkeypatch.setattr(Office, "inputs", staticmethod(lambda s: "other costs"))
    status, body = ask("GET", "/export", CAIO)
    assert status == 409 and "older than the costs" in body["error"]["message"]


def test_a_changed_export_is_noticed(out, tmp_path):
    shutil.copytree(out[1] / "exports/stage-21", tmp_path / "x")
    f = tmp_path / "x" / "funding_limits.json"
    f.write_text(f.read_text(encoding="utf-8").replace("1000000000", "2000000000"), encoding="utf-8")
    assert exports.read(21, folder=tmp_path / "x")["problems"]
