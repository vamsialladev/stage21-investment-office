"""Routes for the investment office: `/api/v1/stage21/...` and the pages under `/investment`. The rules live in the
stage files."""

from __future__ import annotations

import re
from typing import TYPE_CHECKING, Any

from meridian.core import exports
from meridian.core.approvals import Identity
from meridian.core.scenario import GROUP_ID
from meridian.stages.s21_config import volumes
from meridian.stages.s21_office import NotFeasible, Office
from meridian.stages.s21_portfolio import fewer_people
from meridian.stages.s23_cases import InvalidRequest, NotFound
from meridian.web.pages21 import DivisionSite, InvestmentSite

if TYPE_CHECKING:
    from meridian.web.server import App

PREFIX = "/investment"
SITE, MINE = InvestmentSite(), DivisionSite()
CASE = r"(CASE-\d{6})"
NUMBERS = ("portfolio_ceiling_minor", "vendor_price_change_bp", "version", "amount_minor", "quarter")


def attach(app: App) -> None:
    app.investment = Office(app.db)


def site(app: App) -> InvestmentSite:
    return SITE


def lands(who: Identity) -> bool:
    return who.role in ("caio", "investment_committee", "program_director", "benefits_reviewer", "board")


def fields(body: dict[str, Any], *need: str) -> dict[str, Any]:
    missing, unknown = [k for k in need if k not in body], sorted(set(body) - set(need))
    if missing or unknown:
        raise InvalidRequest("; ".join([f"missing {k}" for k in missing] + [f"unknown field {k}" for k in unknown]))
    for k, v in body.items():
        if k in NUMBERS:
            if type(v) is float and v.is_integer():  # a form sends 7500.0
                body[k] = v = int(v)
            if type(v) is not int:
                raise InvalidRequest(f"{k} must be a whole number")
        elif not isinstance(v, str) or len(v) > 600:
            raise InvalidRequest(f"{k} has the wrong type or is too long")
    return body


def whole(query: dict[str, str], key: str, default: int | None = None) -> int | None:
    if key not in query:
        return default
    if not re.fullmatch(r"\d{1,11}", query[key]):
        raise InvalidRequest(f"{key} must be a whole number")
    return int(query[key])


def write(s: Office, who: Identity, path: str, body: dict[str, Any]) -> dict[str, Any]:
    if path == "/scenarios":
        if set(body) != {"changes"} or not isinstance(body["changes"], dict):
            raise InvalidRequest("send the two numbers as changes")
        return s.what_if(who, **fields(body["changes"], "portfolio_ceiling_minor", "vendor_price_change_bp"))
    if path == "/recommendations":
        return s.recommend(who, **fields(body, "action_key", "scenario_id", "reason"))
    if path == "/benefits":
        return s.add_benefit(who, **fields(body, "action_key", "owner", "type", "process", "metric", "population"))
    if path == "/observations":
        return s.observe(who, **fields(body, "action_key", "benefit_id", "kind", "document", "amount_minor"))
    if path == "/reviews":
        return s.hold_review(who, **fields(body, "action_key", "quarter", "note"))
    if m := re.fullmatch(f"/decisions/{CASE}", path):
        return s.decide(who, case_id=m[1], **fields(body, "action_key", "version", "outcome", "reason"))
    if m := re.fullmatch(f"/decisions/{CASE}/override", path):
        return s.override(who, case_id=m[1], **fields(body, "action_key", "proposal", "action", "reason", "review_date"))
    if m := re.fullmatch(f"/decisions/{CASE}/appeal", path):
        return s.appeal(who, case_id=m[1], **fields(body, "action_key", "proposal", "text"))
    if m := re.fullmatch(f"/decisions/{CASE}/answer", path):
        return s.answer(who, case_id=m[1], **fields(body, "action_key", "about", "outcome", "message"))
    raise NotFound("no such address")


def api(app: App, method: str, path: str, query: dict[str, str], body: dict[str, Any], who: Identity) -> tuple[int, dict[str, Any]]:
    s = app.investment
    if method == "POST":
        with app.write_lock:
            out = write(s, who, path, body)
            return 200 if out.get("replayed") else 201, {"state": "saved", **out}
    if path == "/mine":
        return 200, s.mine(who)
    s.come_in(who)
    if path == "/portfolio":
        return 200, s.view(query.get("scenario", GROUP_ID))
    if path == "/people":
        return 200, fewer_people(s.serving(), whole(query, "division", 1), whole(query, "engineer_weeks", 200), s.levers(query.get("scenario", GROUP_ID))[0])
    if path == "/pilot":
        return 200, {"bridge": s.bridge(whole(query, "adoption_bp"), whole(query, "cash_bp")), "reviews": s.reviews()}
    if path == "/benefits":
        return 200, {"benefits": s.benefits()}
    if path == "/cases":
        return 200, {"cases": s.cases()}
    if m := re.fullmatch(f"/cases/{CASE}", path):
        return 200, s.case(m[1])
    if path == "/export":
        got = exports.read(21)
        if got["problems"]:
            raise NotFound("The Stage 21 export is missing. Run `python -m meridian demo` first.")
        costs = s.serving()
        if costs["simulated_only"] or got["versions"]["data_version"] != s.inputs(costs):
            raise NotFeasible("The export is older than the costs or proposals that are here now. Run `python -m meridian demo` again.")
        return 200, got["records"]
    raise NotFound("no such address")


def page(app: App, path: str, query: dict[str, str], who: Identity) -> str:
    s = app.investment
    if path == "/investment/mine":
        return MINE.mine(s.mine(who), who)
    s.come_in(who)
    if not s.benefits("BEN-21"):
        raise NotFound("There is no pilot and no ranking yet. Run `python -m meridian demo` first.")
    sid = query.get("scenario", GROUP_ID)
    if path == "/investment":
        return SITE.home(s, s.view(sid), who)
    if path == "/investment/cut":
        return SITE.cut(s, s.view(sid), who)
    if path == "/investment/pilot":
        return SITE.pilot(s, s.bridge(whole(query, "adoption_bp"), whole(query, "cash_bp")), who)
    if path in ("/investment/adoption", "/investment/benefits", "/investment/decisions"):
        name = path.rsplit("/", 1)[1]
        return getattr(SITE, name)(s, volumes(), who) if name == "benefits" else getattr(SITE, name)(s, who)
    if m := re.fullmatch(f"/investment/case/{CASE}", path):
        return SITE.case(s.case(m[1]), who)
    if m := re.fullmatch(r"/investment/proposal/(P-\d\d)", path):
        return SITE.proposal(s, m[1], who)
    raise NotFound("There is no page at this address.")


def static_pages(s: Office) -> dict[str, str]:
    x, cases = InvestmentSite(static=True), s.cases()
    lower = s.view(cases[0]["scenario_id"])
    out = {"index.html": x.home(s, s.view()), "cut.html": x.cut(s, lower), "pilot.html": x.pilot(s, s.bridge()), "adoption.html": x.adoption(s),
           "benefits.html": x.benefits(s, volumes()), "decisions.html": x.decisions(s)}
    out |= {f"proposal-{r['id']}.html": x.proposal(s, r["id"]) for r in lower["rows"]}
    return out | {f"case-{c['case_id']}.html": x.case(c) for c in cases}
