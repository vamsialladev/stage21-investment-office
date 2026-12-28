"""AI Investment Results Explorer: the saved results of Stage 21, read-only.

It reads committed files in `reports/stage-21/` and `exports/stage-21/`, the same ones the read-only snapshot is built
from. It calls no AI model, needs no key, runs no test and saves nothing. Run it:

    python -m pip install -r explorer/requirements.txt
    python -m streamlit run explorer/streamlit_app.py

Fictional company. The 50 proposals are made up, and no saving is verified.
"""

from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import streamlit as st  # noqa: E402

from explorer import figures as fx  # noqa: E402
from explorer.parts import decision, evidence_tab, footer, headline, md, rows, table  # noqa: E402

CEILINGS = {"after": "$35,000,000", "before": "$50,000,000"}
SHOW = ("lost by the cut", "funded", "deferred", "cancelled", "blocked", "all")


def answer_tab(figures: list[fx.Figure]) -> None:
    say = (
        "The third best loses, because it needs a platform that got no money. The rule is easy to check, and it does "
        "not find the most valuable list."
    )
    st.warning(md(f"**30 of 50 proposals keep their money.** {say}"))
    headline(figures, "answer")
    st.subheader("The four recommendations")
    for d in fx.records("decisions"):
        with st.expander(md(f"{d['question']} {d['recommendation']}")):
            decision(d)
    st.caption(
        "Drafted by an AI assistant and approved by Vamsi on 2026-12-27. The people who disagree and decide here are "
        "simulated. Dates follow a simulated calendar, in 2027."
    )


def cut_tab(figures: list[fx.Figure]) -> None:
    rows(figures, "cut")
    left, right = st.columns(2)
    case = left.radio("Money for all proposals", list(CEILINGS), format_func=lambda k: md(CEILINGS[k]), key="ceiling")
    kind = right.selectbox("Show", SHOW, key="state")
    picked = [
        r
        for r in fx.report("portfolio")[case]["rows"]
        if kind in ("all", r["state"])
        or (kind == "lost by the cut" and r["funded_before_the_cut"] and r["state"] != "funded")
    ]
    if picked:
        table(
            [
                {
                    "Place": r["rank"],
                    "Proposal": f"{r['id']} {r['name']}",
                    "Points": r["score_x100"] / 100,
                    "Cost": fx.money(r["cost_minor"]),
                    "Value over five years": fx.money(r["npv_minor"]),
                    "Result": r["state"],
                    "Why": r["why"],
                    "Chosen by the author": "yes" if r["chosen_by_author"] else "",
                }
                for r in picked
            ]
        )
    st.caption(f"{len(picked)} proposals. Synthetic · projected. The author chose eight of the 50 to test the rule.")


def price_tab(figures: list[fx.Figure]) -> None:
    st.markdown("**The rule does not look for the highest value.** It goes down a list of points and funds what fits.")
    p = fx.report("portfolio")
    a = p["after"]
    lists = [("The rule", a["count"]["funded"], a, 0)] + [
        (name, p[k]["funded"], p[k], p[k]["npv_change_minor"])
        for name, k in (
            ("Platform and forecast first", "platform_first"),
            ("Best by value, without those two", "best_without_platform"),
            ("Best by value", "best_by_value"),
        )
    ]
    table(
        [
            {
                "List": name,
                "Proposals": n,
                "Cost": fx.money(x["funded_minor"]),
                "Value over five years": fx.money(x["npv_minor"]),
                "More than the rule": fx.money(more),
            }
            for name, n, x, more in lists
        ]
    )
    rows(figures, "price")
    st.subheader("Other weights")
    table(
        [
            {
                "Fit": w["weights"]["fit"],
                "Value": w["weights"]["value"],
                "Readiness": w["weights"]["ready"],
                "Low risk": w["weights"]["safe"],
                "Funded": w["funded"],
                "Place of the forecast": w["place_of_P-06"],
                "Blocked": ", ".join(w["blocked"]),
                "Cancelled": ", ".join(w["cancelled"]),
            }
            for w in p["other_weights"]
        ]
    )
    st.caption("The author chose the weights and eight of the proposals. This tests the rule and is no finding.")


def pilot_tab(figures: list[fx.Figure]) -> None:
    pilot = fx.report("pilot")
    review = pilot["review"]
    even = pilot["bridge"]["break_even_cash_bp_x100"] / 10_000
    st.warning(
        md(
            f"**Time saved is not cash, and no saving is verified.** The pilot breaks even when {even:.2f}% of the "
            f"time becomes cash. By {review['quarter_ends']}, {fx.money(review['needed_minor'])} has to be verified. "
            f"Until then expansion is on {review['expansion']}."
        )
    )
    rows(figures, "pilot")


def use_tab(figures: list[fx.Figure]) -> None:
    rows(figures, "use")
    table(
        [
            {
                "Department": d["name"],
                "Can use it": f"{d['eligible']:,}",
                "Use it": f"{d['active']:,}",
                "Share": f"{d['active'] / d['eligible']:.0%}",
                "Trained": f"{d['trained']:,}",
                "Stopped": d["left"],
                "Work done twice": fx.render(d["rework_bp"], "bp"),
                "What is in the way": d["bottleneck"],
            }
            for d in fx.report("adoption")["departments"]
        ]
    )
    st.caption("Every count is made up. Nobody was counted.")


def later_tab(figures: list[fx.Figure]) -> None:
    rows(figures, "later")
    r = fx.report("roadmap")
    st.table(
        [
            {"Year": y["year"], "Proposals that start": len(y["starts"]), "Cost": md(fx.money(y["cost_minor"]))}
            for y in r["years"]
        ]
    )
    for i in r["never"]:
        st.markdown(f"**{i} {r['names'][i]} does not come back.** Its work had started, and the cut cancels it.")


def stress_tab(figures: list[fx.Figure]) -> None:
    rows(figures, "stress")
    for r in fx.report("scenarios_observed")["results"]:
        st.markdown(md(f"**Scenario {r['scenario']}, {r['name']}.** What to do: {r['recovery']}"))
    appeal = fx.report("story")["appeal"]
    st.subheader("An appeal (simulated)")
    st.markdown(md(f"**{appeal['division']}:** {appeal['text']}  \n**The board:** {appeal['answer']['message']}"))
    st.caption("Not measured yet: any real proposal, saving, or use by staff.")


def main() -> None:
    st.set_page_config(page_title="AI Investment Results Explorer", page_icon="📊", layout="wide")
    st.title("AI Investment Results Explorer")
    st.markdown(
        "The money for 50 AI proposals falls by 30%. Who loses, and why? These are the **saved results**. Nothing "
        "runs here, and every headline figure has a **Source** button."
    )
    st.info(
        "**Fictional company, synthetic data. This page calls no AI model.** All 50 proposals, their scores and every "
        "dollar are made up. No saving is verified, and no money moved. The investment office app itself runs on one "
        "computer and is not hosted."
    )
    figures = fx.load()
    tabs = st.tabs([*fx.GROUPS.values(), "Evidence"])
    shows = (answer_tab, cut_tab, price_tab, pilot_tab, use_tab, later_tab, stress_tab, evidence_tab)
    for tab, show in zip(tabs, shows, strict=True):
        with tab:
            show(figures)
    footer()


main()
