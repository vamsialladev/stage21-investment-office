# Operations

The group is fictional and the data is synthetic. This runs on one computer. No service level is promised to anyone.

## Targets and measurements

The targets are proposals for a pilot.

| Objective | Target | Result |
|---|---|---|
| Money for the funded proposals above the ceiling | $0 | $0 at both ceilings (synthetic · projected, [portfolio.json](../../../reports/stage-21/portfolio.json)) |
| Proposals without a reason | 0 | 0 of 50 (the same file) |
| Times the price rise is counted | 1 | 1 entry (the same file) |
| Verified cash after the first quarter | half of the plan by 31 March, $385,000 | not verified yet. The demo looks on 6 January, and our own monthly counts would bring only $147,583 by then ([pilot.json](../../../reports/stage-21/pilot.json)) |
| Speed of the pages | not set | not measured yet |

## What to watch

Nothing alerts anyone today, and nothing runs on a schedule. The limits are proposals.

| Signal | Where | Act when |
|---|---|---|
| Verified cash against the model | **Hotel pilot** page | below half at a review. Then expansion stops |
| Share of people who use the assistant | **Use** page | below 21.43%, because then it cannot pay for itself in a year at any share of cash |
| Funded proposals that miss a milestone | not in the app yet | two in a row |
| Running costs | Stage 27's export | any change. Open recommendations stop |
| Overrides | the case page | the review date of one arrives |
| Open appeals | the case page | one waits longer than 10 working days |

## When something fails

| What happens | What the app does | Test |
|---|---|---|
| Stage 27's file is missing or damaged | a stand-in marked SIMULATED ONLY, and no recommendation or approval | `test_nothing_is_decided_on_stand_in_costs` |
| Any file it reads is missing at the full demo | nothing runs and nothing is written | `test_without_an_earlier_stage_nothing_runs` |
| Running costs change while a recommendation waits | it can be declined, not approved | `test_changed_unit_cost_invalidates_funding` |
| The committee changes the list while somebody approves | the older version is refused | `test_an_old_page_cannot_approve_a_newer_version` |
| Four approvals at the same moment | one decision | `test_two_clicks_at_the_same_time_decide_once` |
| The same benefit or document is recorded twice | refused | `test_duplicate_benefit_rejected_and_total_corrected`, `test_only_a_document_verifies_cash` |
| A second approval comes later | the last approval counts, and the older case says so | `test_the_approval_that_came_last_is_in_force` |
| The export is older than the costs | the API does not hand it out | `test_an_old_export_is_not_handed_out` |
| The ceiling does not pay for the mandatory controls | no recommendation | `test_a_list_without_its_controls_cannot_be_recommended` |
| The program restarts | it goes on from the log | `test_a_restart_goes_on_where_it_stopped` |
| Somebody changes the exported file | the reader refuses it | `test_a_changed_export_is_noticed` |

## The money is cut

1. As Chief AI Officer, open **The cut** and enter the new ceiling. Read who loses and why, and what other weights would do.
2. Recommend the list. The committee can change single proposals, with a reason and a date to look again.
3. The committee approves one version. Tell each division on the same day. The [cancellation memo](CANCELLATION_MEMO.md) is an example.
4. Divisions can appeal to the board. The decision stays in force until the board answers. If the board says "look again", **the Chief AI Officer has to send a new recommendation**. The app does not reopen the old one.

## A quarterly review

1. The benefits reviewer records each document under **Benefits**. Only an invoice, a bank statement or a payroll record counts.
2. Open **Hotel pilot**, choose the quarter and write down what you saw. The rule gives the answer.
3. If expansion stops, ask the department with the lowest use what is in the way, before you order more training.

## Back up, restore and roll back

- **Demo data** needs no backup. `python -m meridian demo` rebuilds it.
- **A recorded document cannot be corrected in the app.** A real system needs a reversing entry.
- **Restoring a copy of the database** was not tested for this stage.
- **The software:** go back to the commit before. Stage 25, a project of its own, then uses its stand-in limit of the same amount.
