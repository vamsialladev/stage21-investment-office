"""What Stages 25 and 30 may rely on. Each consumer reads only the fields it needs."""

from __future__ import annotations

import json

import pytest
from jsonschema import Draft202012Validator

from meridian import paths
from meridian.core import exports
from meridian.stages import s21_export
from meridian.stages.s22_config import check_claims


def load(run, name):
    return json.loads((run[1] / "exports" / "stage-21" / f"{name}.json").read_text(encoding="utf-8"))


@pytest.mark.parametrize("name", (*s21_export.RECORDS, "manifest"))
def test_stage21_export_schema(demo21_run, name):
    file = paths.CONTRACTS / f"stage-21-{name.replace('_', '-')}.schema.json"
    schema = json.loads(file.read_text(encoding="utf-8"))
    Draft202012Validator.check_schema(schema)
    errors = [f"{list(e.path)}: {e.message}" for e in Draft202012Validator(schema).iter_errors(load(demo21_run, name))]
    assert not errors, errors[:3]
    check_claims(json.dumps(load(demo21_run, name)))


def test_the_export_reads_back_with_every_checksum(demo21_run):
    got = exports.read(21, folder=demo21_run[1] / "exports" / "stage-21")
    assert got["problems"] == [] and set(got["records"]) == set(s21_export.RECORDS)
    m = load(demo21_run, "manifest")
    assert [i["stage"] for i in m["inputs"]] == [23, 27, 28] and m["fixture_inputs"] == []


def test_stage25_finds_one_limit_and_it_is_the_same_as_before(demo21_run):
    rows = [r for r in load(demo21_run, "funding_limits")["records"] if r["division"] == "Enterprise Technology"]
    fixture = json.loads((paths.UPSTREAM_FIXTURES / "stage-21" / "funding_limits.json").read_text(encoding="utf-8"))["records"]
    assert len(rows) == 1 and rows[0]["allocation_minor"] == fixture[0]["allocation_minor"] == 1_000_000_000
    others = [r for r in load(demo21_run, "funding_limits")["records"] if r is not rows[0]]
    assert all((r["allocation_minor"] is None) == bool(r["why_missing"]) for r in others)


def test_stage30_can_add_up_each_case(demo21_run):
    rows, totals = load(demo21_run, "funding_decision")["records"], load(demo21_run, "portfolio_summary")["records"]
    assert [(t["count"]["funded"], t["funded_minor"]) for t in totals] == [(37, 5_000_000_000), (30, 3_495_000_000), (30, 3_495_000_000)]
    for t in totals[:2]:
        mine = [r for r in rows if r["case"] == t["case"]]
        assert len(mine) == 50 and sum(r["cost_minor"] for r in mine if r["state"] == "funded") == t["funded_minor"]
        assert sum(r["npv_minor"] for r in mine if r["state"] == "funded") == t["npv_minor"]
    limits = load(demo21_run, "funding_limits")["records"]
    assert sum(r["change_funding_minor"] for r in limits) == totals[1]["funded_minor"]


def test_consolidated_benefits_have_one_owner_and_no_mixed_total(demo21_run):
    rows = load(demo21_run, "consolidated_benefits")["records"]
    keys = [(r["process"], r["metric"], r["population"], r["period"]) for r in rows]
    assert len(keys) == len(set(keys)) and all(r["owner"] for r in rows)
    assert not any("total" in k for r in rows for k in r)
    pilot = {r["benefit_id"]: r for r in rows if r["stage"] == 21}
    assert not pilot["BEN-210001"]["is_cash"] and pilot["BEN-210002"]["is_cash"]
    assert not any(r["verified"] for r in rows if r["stage"] == 21), "no document exists in the demo"


def test_modelled_and_verified_cash_are_separate_fields(demo21_run):
    for r in load(demo21_run, "pilot_bridge")["records"]:
        assert r["modelled_cash_minor"] and r["verified_cash_minor"] is None and r["verified"] == "not verified yet"


def test_the_decisions_have_evidence_and_dissent(demo21_run):
    ds = load(demo21_run, "decisions")["records"]
    have = {e["evidence_id"] for e in load(demo21_run, "evidence")["records"]}
    assert len(ds) == 4 and all(set(d["evidence_ids"]) <= have and d["dissent"] and d["disclosure"] for d in ds)
    assert all("Approved by Vamsi on 2026-12-27" in d["approval_status"] for d in ds)
