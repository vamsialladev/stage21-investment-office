"""The decision evidence of Stage 21, written from the saved results: `python -m meridian.stages.s21_docs`.

A test compares the files with the results, so a figure in them cannot go out of date unnoticed."""

from __future__ import annotations

import json
from typing import Any

from meridian import paths
from meridian.stages.s21_config import DISCLOSURE, config
from meridian.stages.s21_decisions import pc, usd
from meridian.stages.s22_config import check_claims
from meridian.stages.s28_docs import head, row

FOLDER = paths.ROOT / "docs" / "stages" / "21"
NOTE = f"> Independent case study on a fictional company. All data is synthetic. {DISCLOSURE}\n"


def decision(d: dict[str, Any]) -> str:
    out = f"\n## {d['decision_id']}: {d['question']}\n\n**{d['recommendation']}** {d['rationale']}\n\n" + head("Option", "Decision", "Why")
    for a in d["alternatives"]:
        out += row(a["name"], "Chosen" if a["chosen"] else "Not chosen", a["reason"])
    return out + (f"\n- **Disagreement (simulated):** {d['dissent']}\n- **For customers:** {d['customer_impact']}\n- **We go back if:** {d['rollback_trigger']}\n"
                  f"- **Who:** recommended by {d['recommender']}, to be decided by {d['approver']}, run by {d['operator']}, appeals to {d['appeal_owner']}\n"
                  f"- **Evidence:** {', '.join(d['evidence_ids'])}. Review on {d['review_date']}. Ends {d['expiry'][:10]}\n")


def bridge(ds: dict[str, dict[str, Any]], p: dict[str, Any]) -> str:
    g, h, k = p["bridge"], p["at_50_percent_cash"], p["claim"]
    out = f"# CFO bridge: from hours to cash\n\n{NOTE}\n**Status: {ds['DEC-210001']['approval_status']}**\n\n## The hotel pilot\n\n"
    out += head("Step", "Plan", "If half becomes cash", "What it is")
    for x in (("Hours released a year", f"{g['hours']:,}", f"{h['hours']:,}", "time"),
              ("Value of that time", usd(g["time_value_minor"]), usd(h["time_value_minor"]), "**time, not cash**"),
              ("Modelled cash", usd(g["modelled_cash_minor"]), usd(h["modelled_cash_minor"]), f"a model: {pc(g['cash_bp'])} or {pc(h['cash_bp'])} of the time"),
              ("Cost of the pilot", usd(g["cost_minor"]), usd(h["cost_minor"]), "$5,000,000 and 10% more than planned"),
              ("First-year return", pc(g["roi_bp"]), pc(h["roi_bp"]), "one year, not discounted"),
              ("**Verified cash**", f"**{g['verified']}**", f"**{h['verified']}**", "an invoice, a statement or a payroll record")):
        out += row(*x)
    out += (f"\nThe pilot breaks even when {g['break_even_cash_bp_x100'] / 10000:.2f}% of the time becomes cash. Its money is not part of the $50,000,000 for change, and the two "
            f"are never added.\n{months(p)}\n## A claim that went back\n\n" + head("", "As claimed", "Supported as cash")
            + row("Benefit", usd(k["claimed_minor"]), usd(k["cash_minor"])) + row("Spent", usd(k["spent_minor"]), usd(k["spent_minor"])) + row("Return", pc(k["claimed_roi_bp"]), pc(k["cash_roi_bp"]))
            + f"\n{usd(k['unsupported_minor'])} goes back to the sponsor, to be split into time, cash and revenue with one owner each.\n")
    return out + decision(ds["DEC-210001"]) + decision(ds["DEC-210004"])


def months(p: dict[str, Any]) -> str:
    """The generous assumption in the bridge, with its size."""
    g, h, a, b = p["bridge"], p["at_50_percent_cash"], p["with_monthly_counts"], p["with_monthly_counts_at_50_percent"]
    out = (f"\n## The plan is generous\n\nThe table above counts {g['active']:,} users from the first day. Our own monthly counts start at 600 and reach 6,000 in month 12, {a['average_active']:,} on average. "
           "Then the first year looks like this:\n\n" + head("", "Plan", "With the monthly counts"))
    for x in (("Hours", f"{g['hours']:,}", f"{a['hours']:,}"), (f"Return if {pc(g['cash_bp'])} becomes cash", pc(g["roi_bp"]), pc(a["roi_bp"])), (f"Return if {pc(h['cash_bp'])} becomes cash", pc(h["roi_bp"]), pc(b["roi_bp"])),
              ("Modelled cash in quarter 1", usd(p["review"]["forecast_to_date_minor"]), usd(a["first_quarter_cash_minor"]))):
        out += row(*x)
    return out + (f"\nSo with the monthly counts the pilot loses money in its first year, even if half of the time becomes cash. The test for quarter 1 asks for {usd(p['review']['needed_minor'])}, which is more than the monthly counts can bring. We keep the test, because the money was "
                  f"asked for with the plan. If fewer than {p['lowest_use_bp'] / 100:.2f}% of the people use the assistant, it cannot pay for itself in a year, even if every minute became cash.\n")


def roadmap(ds: dict[str, dict[str, Any]], f: dict[str, Any], r: dict[str, Any]) -> str:
    a, b, x = f["before"], f["after"], f["price_rise"]
    out = f"# Five-year roadmap after the cut\n\n{NOTE}\n**Status: {ds['DEC-210002']['approval_status']}**\n\n## The cut\n\n" + head("", "Before", "After")
    for name, one, two in (("Ceiling", usd(a["ceiling_minor"]), usd(b["ceiling_minor"])), ("Funded", f"{a['count']['funded']} proposals, {usd(a['funded_minor'])}", f"{b['count']['funded']} proposals, {usd(b['funded_minor'])}"),
                           ("Net benefit a year", usd(a["net_minor"]), usd(b["net_minor"])), ("Value over five years at 10%", usd(a["npv_minor"]), usd(b["npv_minor"]))):
        out += row(name, one, two)
    out += "\n## Who loses, and why\n\n" + head("Proposal", "Place", "Cost", "Result", "Why", "What would bring it back")
    later = {k for y in r["years"][1:] for k in y["starts"]}
    for p in b["rows"]:
        if p["id"] in b["loses"]:
            back = "nothing. A new proposal can compete" if p["state"] == "cancelled" else (
                f"money for {p['needs']} and for itself" if p["state"] == "blocked" else f"{usd(p['cost_minor'])} and {p['weeks']} engineer-weeks")
            out += row(f"{p['id']} {p['name']}", p["rank"], usd(p["cost_minor"]), p["state"], p["why"], back)
    n = f["platform_first"]
    out += (f"\n## What the rule costs\n\nThe rule goes by points, and value is only part of the points. If the committee funds {' and '.join(n['first'])} first, {n['funded']} proposals get {usd(n['funded_minor'])}. The value over five "
            f"years is {usd(n['npv_minor'])}, which is {usd(n['npv_change_minor'])} **more** than the list above. The price is {len(n['stops'])} proposals that would stop: {', '.join(x['id'] for x in n['stops'])}. "
            "The extra value depends on one platform and one forecast, and both numbers are made up. The committee can choose this with an override that it has to explain.\n")
    m, m2 = f["best_by_value"], f["best_without_platform"]
    out += ("\nThat is not the whole price. An exact search for the highest five-year value with the same money, people and mandatory controls gives:\n\n" + head("List", "Proposals", "Cost", "Value over five years", "More than the rule")
            + row("The rule", b["count"]["funded"], usd(b["funded_minor"]), usd(b["npv_minor"]), "") + row("P-07 and P-06 first", n["funded"], usd(n["funded_minor"]), usd(n["npv_minor"]), usd(n["npv_change_minor"]))
            + row("Best by value, without P-06 and P-07", m2["funded"], usd(m2["funded_minor"]), usd(m2["npv_minor"]), usd(m2["npv_change_minor"])) + row("**Best by value**", m["funded"], usd(m["funded_minor"]), usd(m["npv_minor"]), f"**{usd(m['npv_change_minor'])}**")
            + f"\nThe rule also funds {len(f['funded_below_zero'])} proposals that do not pay back in five years and are not mandatory: " + ", ".join(f"{x['id']} ({usd(x['npv_minor'])})" for x in f["funded_below_zero"])
            + f". And it cancels P-08, which is worth {usd(next(x for x in b['rows'] if x['id'] == 'P-08')['npv_minor'])}. A committee that wants value first should change the weights, and not the results.\n")
    out += "\n## Later years\n\nThis assumes the same ceiling each year, the same prices and no new proposals. That is a planning picture, not a promise.\n\n" + head("Year", "Starts", "Cost")
    for y in r["years"]:
        out += row(y["year"], f"{len(y['starts'])} proposals" + (f": {', '.join(y['starts'])}" if 0 < len(y["starts"]) < 25 else ""), usd(y["cost_minor"]))
    out += f"\nSo {len(later)} of the proposals that wait could start in year 2, P-06 and P-07 among them. {', '.join(r['never'])} does not come back. The hiring plan for the platform teams belongs to Stage 25, a project of its own.\n"
    out += (f"\n## If the AI vendor raises its price\n\nStage 27's entry {', '.join(x['entry_ids'])} adds {usd(x['a_year_minor'])} a year. It reaches P-03, P-04 and P-05 once. The value over five years falls by "
            f"{usd(-x['npv_minor'])}, and the same proposals stay funded.\n\n## Other weights\n\n" + head("Fit", "Value", "Readiness", "Low risk", "Funded", "Place of P-06", "Blocked", "Cancelled"))
    for w in f["other_weights"]:
        out += row(*(w["weights"][k] for k in ("fit", "value", "ready", "safe")), w["funded"], w["place_of_P-06"], ", ".join(w["blocked"]), ", ".join(w["cancelled"]))
    out += "\nThe author chose these weights and eight of the proposals. The table shows that the rule is steady. It is not a finding about real portfolios.\n"
    return out + decision(ds["DEC-210002"])


def quarterly(p: dict[str, Any], a: dict[str, Any]) -> str:
    v, low = p["review"], a["at_30_percent"]
    out = (f"# Quarterly review, quarter {v['quarters']}\n\n{NOTE}\nHeld on {v['held_on']} by the benefits reviewer (simulated), who owns no benefit. **This is an early check:** the quarter ends on {v['quarter_ends']}, and the amounts below are what has to be there by then.\n\n**Result: {'expansion stops' if v['expansion'] == 'stop' else 'expansion may go on'}.**\n\n"
           + head("", "Amount") + row("Modelled cash by the end of the quarter", usd(v["forecast_to_date_minor"])) + row("At least half has to be verified", usd(v["needed_minor"])) + row("Verified", v["verified"])
           + f"\nNote of the reviewer: {v['note']}.\n\n## Who uses it\n\nThese counts are made-up inputs. They are totals by department. Nobody is named or ranked.\n\n" + head("Department", "Use it", "Trained", "Left", "Rework", "Help requests", "What is in the way"))
    for d in sorted(a["departments"], key=lambda d: d["active"] / d["eligible"]):
        out += row(d["name"], f"{d['active']:,} of {d['eligible']:,}", f"{d['trained']:,}", d["left"], pc(d["rework_bp"]), d["tickets"], d["bottleneck"])
    return out + (f"\n## If only 30% use it\n\n{low['hours']:,} hours, {usd(low['modelled_cash_minor'])} of modelled cash and a return of {pc(low['roi_bp'])}. Expansion stops. The benefit owner asks the department with the "
                  "lowest use what is in the way, before anybody orders more training.\n\n## Next\n\n1. The Hospitality finance partner brings one document that spending stopped.\n2. The Hospitality operations lead "
                  f"fixes the shared devices in housekeeping.\n3. The next review is on {config()['pilot']['next_review']}.\n")


def cancellation(ds: dict[str, dict[str, Any]], f: dict[str, Any]) -> str:
    r = next(x for x in f["after"]["rows"] if x["id"] == "P-08")
    out = (f"# Cancellation memo: {r['id']} {r['name']}\n\n{NOTE}\n**Status: {ds['DEC-210003']['approval_status']}**\n\nTo the team: the work was good, and we stop it. The money for change fell by 30%. Your project is number {r['rank']} of 50, and the "
           "money ran out before it. That says nothing about you.\n\n" + head("", "") + row("Written off", usd(config()["written_off"]["P-08"])) + row("Not spent any more", usd(r["cost_minor"]))
           + row("What we give up over five years (synthetic · projected)", f"{usd(r['npv_minor'])}, with the money back in {r['payback_months']} months. The rule goes by points, and value is 30 of 100")
           + row("Owner of the shutdown", "Transformation director (simulated)") + row("First step", "Save the test cases and the list of guest questions. P-05 can use both")
           + row("People", "Nobody loses a job because of this decision (made up)"))
    out += "\n## To the other teams that lose their money\n\nNothing of yours had started, so nothing is written off. You can appeal to the board, and you compete again next year.\n\n" + head("Proposal", "Division", "Why", "What would bring it back")
    for x in f["after"]["rows"]:
        if x["id"] in f["after"]["loses"] and x["id"] != "P-08":
            out += row(f"{x['id']} {x['name']}", x["division_name"], x["why"], f"money for {x['needs']} and for itself" if x["state"] == "blocked" else f"{usd(x['cost_minor'])} and {x['weeks']} engineer-weeks")
    return out + decision(ds["DEC-210003"])


def build() -> dict[str, str]:
    def load(name: str) -> Any:
        return json.loads((paths.reports(21) / f"{name}.json").read_text(encoding="utf-8"))
    ds = {d["decision_id"]: d for d in json.loads((paths.exports(21) / "decisions.json").read_text(encoding="utf-8"))["records"]}
    p, f = load("pilot"), load("portfolio")
    out = {"CFO_BRIDGE.md": bridge(ds, p), "ROADMAP.md": roadmap(ds, f, load("roadmap")), "QUARTERLY_REVIEW.md": quarterly(p, load("adoption")),
           "CANCELLATION_MEMO.md": cancellation(ds, f)}
    for text in out.values():
        check_claims(text)
    return out


def main() -> None:
    FOLDER.mkdir(parents=True, exist_ok=True)
    for name, text in build().items():
        (FOLDER / name).write_text(text, encoding="utf-8", newline="\n")
        print(f"wrote docs/stages/21/{name}")


if __name__ == "__main__":
    main()
