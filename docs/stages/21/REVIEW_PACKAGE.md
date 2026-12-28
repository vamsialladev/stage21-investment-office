# Review package

What to inspect, and what is not proven. The group is fictional, all data is synthetic and all roles are simulated.

**A second AI agent read this stage before the pull request.** It had not seen the work before and reported 23 findings, five of them serious. The code, the tests or the documents were changed, or the limit is in the table of differences below. That is a self-check with the same kind of tool, and no independent review.

**Independent review: pending.** The owner approved the plan on 2026-12-25. The four recommendations and the choices D-116 to D-125 were drafted by an AI coding assistant and approved by Vamsi on 2026-12-27.

| Area | What to read | What backs it up | Not proven |
|---|---|---|---|
| The cut | [Roadmap](ROADMAP.md) | `test_funding_cut_50_to_35`, `test_at_every_ceiling_a_reason_is_true`, `test_the_rule_has_a_price_and_we_say_so`, `test_the_search_by_value_against_every_list` | anything about a real portfolio. The author chose eight proposals so that the cut has something to show |
| Hours and cash | [CFO bridge](CFO_BRIDGE.md) | `test_pilot_20pct`, `test_monthly_counts_make_the_pilot_worse`, `test_break_even_conversion_at_the_figure`, `test_only_a_document_verifies_cash` | the hours, the 20% and the cost. All are inputs |
| Discounting | [discounting.json](../../../reports/stage-21/discounting.json) | `test_dcf_payback_and_irr_uniqueness` | |
| One price rise | [portfolio.json](../../../reports/stage-21/portfolio.json) | `test_vendor_price_flows_once` | the price itself |
| Use | [Quarterly review](QUARTERLY_REVIEW.md) | scenario 03 | every count. Nobody was counted |
| Separate people | [D-120](../../DECISIONS.md#stage-21-transformation-and-investment) | `test_a_cut_is_recommended_and_approved_by_two_people`, `test_a_division_sees_its_own_and_appeals_to_the_board` | that real people would disagree |
| Stage 25 | [funding_limits.json](../../../exports/stage-21/funding_limits.json) | `test_stage25_finds_one_limit_and_it_is_the_same_as_before` | that Stage 25's planner reads it. The test for that is in the working repository, where the planner is |
| Pages | [Walkthrough](WALKTHROUGH.md) | `test_from_a_recommendation_through_an_override_to_an_appeal`, `test_the_cut_with_the_keyboard_only`, `test_investment_pages_pass_axe` | screen-reader use, and browsers other than Chromium |

Scenarios: 3 of 3 (synthetic · measured, [scenarios_observed.json](../../../reports/stage-21/scenarios_observed.json)). The same author wrote the rules, the cases and the expected answers.

## Differences from the approved plan

| Planned | Built |
|---|---|
| An invoice in the demo | none. The demo shows "not verified yet". A document can be recorded in the app and in the tests |
| An override in the demo | the demo shows one that is refused. Overrides that work are in the tests |
| Process mining on event logs | not built. The Use page shows made-up counts by department |
| A price change in Stage 27's app reaches this stage at once | only through a full rebuild |
| A readiness score with its reasons | a number without reasons |
| A dissent on each override | a reason and a date to look again. There is no field for who disagreed |
| A page for the hiring limit | only the API (`/people`) |
| Only the recommender is kept from approving | true, and it means that a member of the committee can change a list and approve the change. The page then says so |

## For a human reviewer

1. Work out the pilot by hand: 10,000 people, 60%, 20 minutes, 220 days, $35 an hour, 20% cash, $5,500,000.
2. Read [what the rule costs](ROADMAP.md#what-the-rule-costs). Would you take the best list by value instead?
3. Follow the [walkthrough](WALKTHROUGH.md) and try to fund P-06 alone.
4. Change the weights in `config/stage21.json`. When does the answer turn?
