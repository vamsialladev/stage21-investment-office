"""Pages for the investment office. Same rules as the other pages: `static=True` leaves out every form."""

from __future__ import annotations

from typing import Any

from meridian.core.approvals import Identity
from meridian.stages.s21_config import DISCLOSURE, config, serving_costs
from meridian.stages.s21_finance import check_claim, lowest_use_bp, pilot, with_monthly_counts
from meridian.stages.s21_office import CAN, DOCUMENTS
from meridian.stages.s21_portfolio import below_zero, best_by_value, needed_first, other_weights
from meridian.web.pages import esc, table, when
from meridian.web.pages_forms import FormSite, name, pc, td, th, usd

STATES = {"funded": "Funded", "blocked": "Blocked", "cancelled": "Cancelled", "deferred": "Deferred"}
CASES = {"waiting": "Waiting for the committee", "approved": "Approved", "declined": "Declined"}
EVENTS = {"recommended": "Recommended", "overridden": "Changed by the committee", "decided": "Decision", "appealed": "Appeal", "answered": "Board's answer"}
TYPES = {"time_released": "Time, not cash", "cash_saved": "Cash", "revenue": "Revenue", "cost_avoided": "Cost avoided"}

WEIGHTS = {"fit": "fit", "value": "value", "ready": "readiness", "safe": "low risk"}


def state(c: dict[str, Any]) -> str:
    """Approved, and by what it was replaced, if a later approval counts now."""
    return CASES[c["state"]] + (f", replaced by {c['replaced_by']}" if c["replaced_by"] else "") + (", no longer current" if c["why_not_current"] else "")


def k(minor: int) -> str:
    """Large sums in $ thousand are easier to compare."""
    return f"{minor / 100_000:,.0f}"


class InvestmentSite(FormSite):
    brand = "Investment office"
    nav = (("home", "Ranking"), ("cut", "The cut"), ("pilot", "Hotel pilot"), ("adoption", "Use"), ("benefits", "Benefits"), ("decisions", "Decisions"))
    home_path = "/investment"
    base = "/api/v1/stage21/"

    def url(self, page: str) -> str:
        if self.static:
            return "index.html" if page == "home" else f"{page.replace('/', '-')}.html"
        return "/investment" if page == "home" else f"/investment/{page}"

    def notice(self) -> str:
        return ("Fictional company, made-up proposals, synthetic data. No AI model is called and no money moves. "
                + ("This is a recorded example: it is read-only." if self.static else "Runs on this computer only."))

    @staticmethod
    def pick(ident: str, field: str, label: str, options: list[tuple[str, str]], number: bool = False) -> str:
        return (f'<div><label for="{ident}">{esc(label)}</label><select id="{ident}" name="{field}"{" data-scale=1" if number else ""}>'
                + "".join(f'<option value="{esc(v)}">{esc(t)}</option>' for v, t in options) + "</select></div>")

    @staticmethod
    def line(ident: str, field: str, label: str, kind: str = "text", more: str = "") -> str:
        return f'<div><label for="{ident}">{esc(label)}</label><input id="{ident}" name="{field}" type="{kind}" {more} required></div>'

    # The ranking and the cut --------------------------------------------------------------------------------------

    def ranking(self, v: dict[str, Any], rows: list[dict[str, Any]], caption: str) -> str:
        out = "".join(
            f'<tr><th scope="row"><a href="{self.url("proposal/" + r["id"])}">{r["id"]} {esc(r["name"])}</a></th>{td("Place", r["rank"], True)}{td("Points", format(r["score_x100"] / 100, ".1f"), True)}'
            f"{td('Costs', k(r['cost_minor']), True)}{td('Five-year value', k(r['npv_minor']), True)}{td('Result', STATES[r['state']], css='good' if r['state'] == 'funded' else 'bad')}{td('Why', r['why'])}</tr>" for r in rows)
        return table(caption, [("Proposal", False), ("Place", True), ("Points", True), ("Costs, $k", True), ("Five-year value, $k", True), ("Result", False), ("Why", False)], out, caption)

    def totals(self, v: dict[str, Any]) -> str:
        n = v["count"]
        return (f'<div class="verdict"><strong>{n["funded"]} of {len(v["rows"])} proposals get {usd(v["funded_minor"])}.</strong><p>They asked for {usd(v["asked_minor"])} and the ceiling is {usd(v["ceiling_minor"])}. '
                f'Blocked: {n["blocked"]}. Cancelled: {n["cancelled"]}. Deferred: {n["deferred"]}.</p></div>')

    def try_form(self, v: dict[str, Any], who: Identity | None, goto: str) -> str:
        if self.static or not who or who.role not in CAN["what_if"]:
            return ""
        rise = serving_costs()["rise_bp"]
        options = [("0", "No change")] + ([(str(rise), f"Up {pc(rise)}, as Stage 27 booked it")] if rise else [])
        return (f'<form class="panel" data-api="{self.base}scenarios" data-kind="scenario" data-goto="{goto}"><h2>Try another ceiling</h2><p>This changes no decision.</p><div class="fields">'
                + self.number("ceiling", "portfolio_ceiling_minor", "Money for change, $", v["ceiling_minor"] // 100, 100) + self.pick("prices", "vendor_price_change_bp", "Price of the outside AI model", options)
                + '</div><button type="submit">Rank and fund again</button><p role="status" aria-live="polite"></p></form>')

    def home(self, s: Any, v: dict[str, Any], who: Identity | None = None) -> str:
        w, seen, first = config()["weights"], s.approved(), v["scenario_id"].endswith("GROUP")
        told = ""
        if seen and first:
            x = seen["selection"]
            told = (f'<div class="verdict"><strong>In force: {seen["case_id"]}, {x["count"]["funded"]} proposals for {usd(x["funded_minor"])}.</strong><p><a href="{self.url("case/" + seen["case_id"])}">Open the approved list</a>. '
                    f'Below is the list before the cut, with {usd(v["ceiling_minor"])}.</p></div>')
        body = (f'<h1>Which proposals get money?</h1><p class="lead">Mandatory controls first. Then down the list, funding what fits in money and in engineer-weeks. A proposal without its prerequisite is blocked.</p>{told}{self.totals(v)}'
                f'<p>Points: {w["fit"]}% fit, {w["value"]}% value, {w["ready"]}% readiness, {w["safe"]}% low risk. The weights are the author\'s choice. '
                f'<a href="{self.url("cut")}">See what a 30% cut does</a>.</p>'
                f'<p>This is money for change. The $10,000,000 that runs Enterprise Technology each year is another budget (Stage 25), and so is the money of the hotel pilot.</p>')
        if v["serving_simulated_only"]:
            body += "<p><strong>Stage 27's file is missing or damaged, so the running costs are a stand-in (SIMULATED ONLY).</strong></p>"
        body += self.ranking(v, v["rows"], "All proposals (synthetic · projected)") + f'<p class="muted">{esc(DISCLOSURE)}</p>'
        return self.page("Ranking", body, current="home", who=who)

    def cut(self, s: Any, v: dict[str, Any], who: Identity | None = None) -> str:
        c = config()["ceilings_minor"]
        if v["scenario_id"].endswith("GROUP") and not self.static:
            seen = s.approved()
            body = (f'<h1>What if the money is cut?</h1><p class="lead">{"The first plan was" if seen else "The plan is"} {usd(v["funded_minor"])} for {v["count"]["funded"]} proposals. Enter a lower ceiling, for example {usd(c["after"])}.</p>')
            if seen:
                body += f'<p>The committee has already approved one: <a href="{self.url("case/" + seen["case_id"])}">{seen["case_id"]}</a>. <a href="/investment/cut?scenario={seen["scenario_id"]}">Look at that cut</a>.</p>'
            return self.page("The cut", body + self.try_form({"ceiling_minor": c["after"]}, who, "/investment/cut"), current="cut", who=who)
        base = s.view()
        lost = [r for r in v["rows"] if r["id"] in v["loses"]]
        rows = "".join(f"<tr>{th(label)}{td('Before', fn(base), True)}{td('After', fn(v), True)}</tr>" for label, fn in (
            ("Ceiling", lambda x: usd(x["ceiling_minor"])), ("Funded", lambda x: f"{x['count']['funded']} proposals"), ("Spent on them", lambda x: usd(x["funded_minor"])),
            ("Net benefit a year", lambda x: usd(x["net_minor"])), ("Value over five years, at 10%", lambda x: usd(x["npv_minor"]))))
        top = next((r for r in lost if r["state"] == "blocked"), None)
        body = f'<h1>From {usd(base["ceiling_minor"])} to {usd(v["ceiling_minor"])}</h1><p class="lead">{len(lost)} proposals lose their money. Each one gets a reason.</p>'
        if top:
            body += f'<div class="verdict"><strong>{esc(top["name"])} is number {top["rank"]} on the list and still loses.</strong><p>{esc(top["why"])}</p></div>'
            n = needed_first(s.serving(), v["ceiling_minor"], top["id"])
            if n["possible"] and not v["with_price_rise"]:
                more = n["npv_change_minor"]
                body += (f'<p>If {" and ".join(n["first"])} went first, {len(n["stops"])} others would stop, and the value over five years would be {usd(abs(more))} {"higher" if more > 0 else "lower"}. '
                         'The rule goes by points, so it does not do that. The committee can, with an override.</p>')
        if not v["with_price_rise"] and v["ceiling_minor"] == c["after"]:
            m, bad = best_by_value(s.serving(), v["ceiling_minor"]), below_zero(v)
            body += (f'<p>The list with the highest five-year value for the same money would be worth {usd(m["npv_change_minor"])} more, with {m["funded"]} proposals. The rule also funds {len(bad)} proposals that do not pay back in five years '
                     f'({", ".join(x["id"] for x in bad)}). That is what ranking by points costs, on made-up numbers.</p>')
        body += "<p>Only the money for change is cut. The $10,000,000 that runs Enterprise Technology each year stays as it is (Stage 25).</p>"
        body += table("Before and after", [("What", False), ("Before", True), ("After", True)], rows, "Synthetic · projected") + "<h2>Who loses, and why</h2>"
        body += self.ranking(v, lost, "Funded before, not now") if lost else "<p>Nobody loses.</p>"
        if v["with_price_rise"]:
            body += f'<p>This includes the price rise of the outside AI model, from Stage 27\'s entry {", ".join(serving_costs()["rise_entry_ids"])}. It is counted once.</p>'
        rows = "".join(f"<tr>{th(', '.join(t + ' ' + str(w['weights'][n]) for n, t in WEIGHTS.items()))}{td('Funded', w['funded'], True)}{td('Place of P-06', w['place_of_P-06'], True)}{td('Blocked', ', '.join(w['blocked']) or 'none')}{td('Cancelled', ', '.join(w['cancelled']) or 'none')}</tr>" for w in other_weights(s.serving()))
        body += f'<h2>Does it depend on the weights?</h2><p>The cut to {usd(c["after"])}, with six sets of weights. The author chose the sets and eight of the proposals, so this is a check of the rule and not a finding.</p>' + table(
            "Other weights", [("Weights in %", False), ("Funded", True), ("Place of P-06", True), ("Blocked", False), ("Cancelled", False)], rows)
        if not self.static and who and who.role in CAN["recommend"]:
            body += self.form("recommendations", "Recommend this list", "The investment committee decides. You cannot approve your own recommendation.", "Recommend", "decisions", self.hidden(scenario_id=v["scenario_id"]) + self.text("reason", "reason", "Why?"))
        return self.page("The cut", body + self.try_form(v, who, "/investment/cut"), current="cut", who=who)

    def proposal(self, s: Any, pid: str, who: Identity | None = None) -> str:
        done = s.approved()
        now, later = s.view(), done["selection"] if done else None
        r = next((x for x in now["rows"] if x["id"] == pid), None)
        if r is None:
            return self.error(404, f"There is no proposal {pid}.", who)
        states = [("With $50,000,000", r)] + ([(f"After the cut, {done['case_id']}", next(x for x in later["rows"] if x["id"] == pid))] if later else [])
        rows = "".join(f"<tr>{th(label)}{td('Result', STATES[x['state']], css='good' if x['state'] == 'funded' else 'bad')}{td('Why', x['why'])}</tr>" for label, x in states)
        facts = [("Division", r["division_name"]), ("Costs once", usd(r["cost_minor"])), ("Costs a year", usd(r["run_minor"]) + (", from Stage 27's ledger" if r["serving"] else "")), ("Brings a year", usd(r["benefit_minor"])),
                 ("Value over five years, at 10%", usd(r["npv_minor"])), ("Money back after", f"{r['payback_months']} months" if r["payback_months"] else "never"),
                 ("Yearly return (IRR)", f"{r['irr_bp'] / 100:.1f}%" if r["irr_bp"] is not None else "we show none"), ("Fit, readiness, risk", f"{r['fit']}, {r['ready']}, {r['risk']} of 100"), ("Engineer-weeks", r["weeks"]), ("Needs", r["needs"] or "nothing"),
                 ("Where it comes from", "the author chose its numbers" if r["chosen_by_author"] else "its numbers come from a fixed random seed")]
        body = (f'<p><a href="{self.url("home")}">The ranking</a></p><h1>{pid} {esc(r["name"])}</h1><p class="lead">Number {r["rank"]} of 50 with {r["score_x100"] / 100:.1f} points.</p>'
                + table("Results", [("When", False), ("Result", False), ("Why", False)], rows) + table("Facts", [("What", False), ("Value", False)], "".join(f"<tr>{th(a)}{td('Value', b)}</tr>" for a, b in facts), "Synthetic · projected"))
        return self.page(pid, body, current="home", who=who)

    # The pilot, its use and the benefits --------------------------------------------------------------------------

    def pilot(self, s: Any, g: dict[str, Any], who: Identity | None = None) -> str:
        half, claim = pilot(g["adoption_bp"], 5000), check_claim(**config()["claim"])
        seen = usd(g["verified_cash_minor"]) if g["verified_cash_minor"] is not None else "Not verified yet"
        steps = [("Hours released", f"{g['hours']:,}", f"{g['active']:,} people, {config()['pilot']['minutes']} minutes on {config()['pilot']['days']} days"), ("Value of that time", usd(g["time_value_minor"]), "Time, not cash. Nobody is paid less"),
                 (f"Cash, if {pc(g['cash_bp'])} of it turns into cash", usd(g["modelled_cash_minor"]), "A model, not a saving"), ("Cost of the pilot", usd(g["cost_minor"]), "$5,000,000 and 10% more than planned"),
                 ("First-year return", pc(g["roi_bp"]), f"At 50% cash it would be {pc(half['roi_bp'])}"), ("Cash that Finance has seen", seen, "Only an invoice, a statement or a payroll record counts")]
        rows = "".join(f"<tr>{th(a)}{td('Amount', b, True)}{td('What it is', c)}</tr>" for a, b, c in steps)
        need = "It cannot break even." if not g["break_even_reachable"] else f"It breaks even when {g['break_even_cash_bp_x100'] / 10000:.2f}% of the time becomes cash."
        body = (f'<h1>Time saved is not cash</h1><p class="lead">The hotel assistant frees {g["hours"]:,} hours a year. {need}</p>' + table("The bridge", [("Step", False), ("Amount", True), ("What it is", False)], rows, "From hours to cash (synthetic · projected)")
                + "<p>The pilot has its own money. It is not part of the $50,000,000, and the two are never added.</p>")
        if g["adoption_bp"] == config()["pilot"]["adoption_bp"]:
            a, b = with_monthly_counts(g["cash_bp"]), with_monthly_counts(5000)
            body += (f'<p><strong>This is generous.</strong> It counts {g["active"]:,} users from the first day. With our own monthly counts it is {a["hours"]:,} hours and a return of {pc(a["roi_bp"])}. At 50% cash it would be {pc(b["roi_bp"])}. '
                     f'Below {lowest_use_bp() / 100:.2f}% of the people, it cannot pay for itself in a year.</p>')
        rev = s.reviews()
        body += "<h2>Quarterly reviews</h2>" + ("".join(f'<div class="panel"><h3>Quarter {x["quarters"]}: {"expansion stops" if x["expansion"] == "stop" else "expansion may go on"}</h3><p>{"An early check on " + x["held_on"] + ". " if x["early"] else ""}The model expects {usd(x["forecast_to_date_minor"])} by {x["quarter_ends"]}. At least half has to be verified, {usd(x["needed_minor"])}. Verified: {usd(x["verified_minor"]) if x["verified_minor"] is not None else "nothing yet"}.</p><p>{esc(x["note"])}. {esc(name(x["actor"]))}.</p></div>' for x in rev) or "<p>No review yet, so nothing may expand.</p>")
        if who and who.role in CAN["review"]:
            body += self.form("reviews", "Hold a review", "The rule gives the answer. You add what you saw.", "Record the review", "pilot", '<div class="fields">' + self.pick("quarter", "quarter", "Quarter", [(str(n), str(n)) for n in range(1, 5)], True) + "</div>" + self.text("note", "note", "What did you see?"))
        body += (f'<h2>A claim that we sent back</h2><p>A sponsor says {usd(claim["claimed_minor"])} of benefit for {usd(claim["spent_minor"])}. That looks like {pc(claim["claimed_roi_bp"])}. Only {usd(claim["cash_minor"])} is supported as cash, which is {pc(claim["cash_roi_bp"])}. '
                 f'The other {usd(claim["unsupported_minor"])} goes back to be split into time, cash and revenue, each with an owner.</p>')
        return self.page("Hotel pilot", body, current="pilot", who=who)

    def adoption(self, s: Any, who: Identity | None = None) -> str:
        c = config()
        rows = "".join(f"<tr>{th(d['name'])}{td('Use it', '{:,} of {:,}'.format(d['active'], d['eligible']), True)}{td('Share', pc(d['active'] * 10_000 // d['eligible'] // 100 * 100), True)}{td('Trained', format(d['trained'], ','), True)}{td('Left', d['left'], True)}{td('Rework', pc(d['rework_bp']), True)}{td('Help requests', d['tickets'], True)}{td('What is in the way', d['bottleneck'])}</tr>"
                       for d in sorted(c["departments"], key=lambda d: d["active"] / d["eligible"]))
        low, months = pilot(3000), c["months_active"]
        by_month = "".join(f"<tr>{th('Month ' + str(n))}{td('People', format(x, ','), True)}</tr>" for n, x in enumerate(months, 1))
        body = (f'<h1>Who uses it?</h1><p class="lead">{months[-1]:,} of {c["pilot"]["people"]:,} people in month 12. These counts are inputs that the author made up. Nobody was counted, and nobody is named or ranked.</p>'
                + table("Departments", [("Department", False), ("Use it", True), ("Share", True), ("Trained", True), ("Left", True), ("Rework", True), ("Help requests", True), ("What is in the way", False)], rows, "Lowest use first (synthetic · unverified (assumption))")
                + f'<h2>If only 30% use it</h2><p>{low["hours"]:,} hours, {usd(low["modelled_cash_minor"])} of modelled cash and a return of {pc(low["roi_bp"])}. Then expansion stops, and we ask the department with the lowest use first.</p>'
                + "<h2>Month by month</h2><p>The bridge counts all 6,000 people for the whole year. The months show that this is generous: fewer people used it in the first months.</p>"
                + table("Months", [("Month", False), ("People who use it", True)], by_month))
        return self.page("Use", body, current="adoption", who=who)

    def benefits(self, s: Any, counted: dict[str, Any], who: Identity | None = None) -> str:
        rows = "".join(f"<tr>{th(b['benefit_id'])}{td('What', b['metric'].capitalize() + ', ' + b['process'])}{td('Kind', TYPES[b['type']])}{td('Owner', b['owner'])}{td('Stage', b['stage'], True)}{td('Verified', 'Yes' if any(e['status'] == 'measured' for e in b['observations']) else 'Not yet')}</tr>" for b in s.benefits())
        body = ('<h1>One owner for each benefit</h1><p class="lead">The same benefit cannot be recorded twice. Time, cash and revenue are never added together.</p>'
                + table("Benefits", [("Benefit", False), ("What", False), ("Kind", False), ("Owner", False), ("Stage", True), ("Verified by a document", False)], rows))
        if who and who.role in CAN["claim"]:
            body += self.form("benefits", "Record a benefit", "If the same process, measure and group of people is there already, this is refused, also as another kind.", "Record", "benefits",
                              '<div class="fields">' + self.line("owner", "owner", "Owner, one role") + self.pick("type", "type", "Kind", list(TYPES.items())) + self.line("process", "process", "Process") + self.line("metric", "metric", "Measure") + self.line("population", "population", "Which people") + "</div>")
        if who and who.role in CAN["observe"]:
            cash = [(b["benefit_id"], b["benefit_id"] + " " + b["metric"]) for b in s.benefits("BEN-21")]
            body += self.form("observations", "Confirm with a document", "Use made-up numbers only. A document number counts once, and only for cash. Two numbers for the same saving would count twice, so look first.", "Count it", "benefits",
                              '<div class="fields">' + self.pick("benefit", "benefit_id", "Benefit", cash) + self.pick("kind", "kind", "Document", [(d, d.capitalize()) for d in DOCUMENTS]) + self.line("document", "document", "Number, like INV-1001", more='pattern="[A-Z]{2,5}-[0-9]{3,8}"') + self.number("amount", "amount_minor", "Amount, $", "", 100, "0.01") + "</div>")
        rows = "".join(f"<tr>{th(x['what'])}{td('Stage', x['stage'], True)}{td('Count', format(x['count'], ','), True)}</tr>" for x in counted["rows"])
        body += "<h2>Work that other stages counted</h2><p>Cases of work, not money. None of it is a saving.</p>" + (table("Counts", [("What", False), ("Stage", True), ("Count", True)], rows, "Synthetic · measured") if rows else "<p>The files of Stages 23 and 28 are missing.</p>")
        return self.page("Benefits", body, current="benefits", who=who)

    # Decisions ----------------------------------------------------------------------------------------------------

    def decisions(self, s: Any, who: Identity | None = None) -> str:
        rows = "".join(f'<tr><th scope="row"><a href="{self.url("case/" + c["case_id"])}">{c["case_id"]}</a></th>{td("Ceiling", usd(c["selection"]["ceiling_minor"]), True)}{td("Funded", c["selection"]["count"]["funded"], True)}{td("Version", c["version"], True)}{td("State", state(c))}</tr>' for c in s.cases())
        body = ('<h1>Decisions</h1><p class="lead">The Chief AI Officer recommends, the investment committee decides, and the board hears appeals. These are three different people.</p>'
                + (table("Cases", [("Case", False), ("Ceiling", True), ("Funded", True), ("Version", True), ("State", False)], rows) if rows else "<p>Nothing has been recommended yet.</p>"))
        if who and who.role in CAN["recommend"]:
            body += f'<p>To recommend a list, open <a href="{self.url("cut")}">the cut</a>.</p>'
        return self.page("Decisions", body, current="decisions", who=who)

    def case(self, c: dict[str, Any], who: Identity | None = None) -> str:
        v, here, forms = c["selection"], f"case/{c['case_id']}", ""
        if c["state"] == "waiting" and who and who.role in CAN["decide"]:
            ver = f'<input type="hidden" name="version" value="{c["version"]}" data-scale="1">'
            for word, ident, say in (("approved", "yes", "Approve"), ("declined", "no", "Decline")):
                forms += self.form(f"decisions/{c['case_id']}", f"{say} version {c['version']}", "You did not recommend it, so you may decide." if word == "approved" else "The Chief AI Officer gets your reason.", say, here,
                                   ver + self.hidden(outcome=word) + self.text(ident, "reason", "What did you check?" if word == "approved" else "Why?"), quiet=word == "declined")
            forms += self.form(f"decisions/{c['case_id']}/override", "Change one proposal", "This makes a new version. The place on the list stays visible.", "Make a new version", here,
                               '<div class="fields">' + self.pick("proposal", "proposal", "Proposal", [(r["id"], f"{r['id']} {r['name']}") for r in v["rows"]]) + self.pick("action", "action", "What", [("fund", "Fund it first"), ("drop", "Take it out")])
                               + self.line("date", "review_date", "Look at it again on", "date") + "</div>" + self.text("because", "reason", "Why?"), quiet=True)
        stale = f'<p class="verdict"><strong>It no longer counts.</strong> {esc(c["why_not_current"])}</p>' if c["why_not_current"] else ""
        changes = "".join(f"<li>{esc(o['proposal'])}: {'funded first' if o['action'] == 'fund' else 'taken out'}. {esc(o['reason'])}. Look again on {esc(o['review_date'])}.</li>" for o in v["overrides"])
        if c["replaced_by"]:
            stale += f'<p class="verdict"><strong>It is not in force any more.</strong> {c["replaced_by"]} was approved later.</p>'
        if changes and c["state"] == "approved" and {e["actor"] for e in c["events"] if e["type"] == "overridden"} & {e["actor"] for e in c["events"] if e["type"] == "decided"}:
            stale += "<p>The same member of the committee changed this list and approved it.</p>"
        body = (f'<p><a href="{self.url("decisions")}">All decisions</a></p><h1>Fund {v["count"]["funded"]} proposals with {usd(v["ceiling_minor"])}</h1><p class="lead"><span data-state-text>{CASES[c["state"]]}</span>, version {c["version"]}</p>{stale}{self.totals(v)}'
                + (f"<h2>What the committee changed</h2><ul>{changes}</ul>" if changes else "") + forms
                + self.ranking(v, [r for r in v["rows"] if r["id"] in {*v["loses"], *v["gains"], *(o["proposal"] for o in v["overrides"])}], "What changes against the first ceiling (synthetic · projected)"))
        for a in c["appeals"]:
            said = f'{"The decision stands" if a["answer"]["outcome"] == "stands" else "The committee has to look again"}. {a["answer"]["message"]}' if a["answer"] else "Waiting for the board"
            body += f'<div class="panel"><h2>Appeal about {esc(a["proposal"])}, {esc(a["division"])}</h2><p>{esc(a["text"])}</p><p><strong>Board:</strong> {esc(said)}</p></div>'
            if not a["answer"] and who and who.role in CAN["answer"]:
                body += self.form(f"decisions/{c['case_id']}/answer", "Answer the appeal", "The division reads your answer.", "Answer", here, self.hidden(about=a["event_id"]) + '<div class="fields">' + self.pick("outcome", "outcome", "Answer", [("stands", "The decision stands"), ("look again", "The committee has to look again")]) + "</div>" + self.text("message", "message", "Why?"))
        log = "".join(f"<tr>{th(EVENTS[e['type']])}{td('Who', name(e['actor']))}{td('Note', e['payload'].get('reason') or e['payload'].get('text') or e['payload'].get('message'))}{td('When', when(e['ts']))}</tr>" for e in c["events"])
        body += "<h2>History</h2>" + table("History", [("Step", False), ("Who", False), ("Note", False), ("When", False)], log)
        return self.page(c["case_id"], body, current="decisions", who=who)


class DivisionSite(InvestmentSite):
    """What a division sees: its own proposals, and no way to the rest."""
    nav = (("home", "Your proposals"),)
    home_path = "/investment/mine"

    def url(self, page: str) -> str:
        return "/investment/mine" if page in ("home", "mine") else super().url(page)

    def mine(self, v: dict[str, Any], who: Identity | None = None) -> str:
        body = f'<h1>{esc(v["division"])}: your proposals</h1>'
        if not v["case_id"]:
            return self.page("Your proposals", body + "<p>The committee has not decided yet.</p>", current="home", who=who)
        rows = "".join(f"<tr>{th(r['id'] + ' ' + r['name'])}{td('Place', r['rank'], True)}{td('Costs', usd(r['cost_minor']), True)}{td('Result', STATES[r['state']], css='good' if r['state'] == 'funded' else 'bad')}{td('Why', r['why'])}</tr>" for r in v["rows"])
        body += '<p class="lead">You see only your own division. The board hears appeals.</p>' + table("Your proposals", [("Proposal", False), ("Place", True), ("Costs", True), ("Result", False), ("Why", False)], rows)
        for a in v["appeals"]:
            body += f'<div class="panel"><p><strong>{esc(a["proposal"])}:</strong> {esc(a["text"])}</p><p><strong>Board:</strong> {esc((("The decision stands. " if a["answer"]["outcome"] == "stands" else "The committee has to look again. ") + a["answer"]["message"]) if a["answer"] else "Waiting for an answer")}</p></div>'
        lost = [(r["id"], f"{r['id']} {r['name']}") for r in v["rows"] if r["state"] != "funded"]
        if lost:
            body += self.form(f"decisions/{v['case_id']}/appeal", "Appeal to the board", "The decision stays as it is until the board answers.", "Send", "mine", '<div class="fields">' + self.pick("proposal", "proposal", "Proposal", lost) + "</div>" + self.text("text", "text", "What did the committee miss?"))
        return self.page("Your proposals", body, current="home", who=who)
