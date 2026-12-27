# Architecture

The group is fictional and the data is synthetic. The 50 proposals, their scores and every dollar are made up. No AI model is called and no money moves.

The rules are plain functions. `s21_finance.py` holds the pilot, the claim, discounting and the quarterly rule. `s21_portfolio.py` ranks the proposals and spends the money.
`s21_office.py` checks the role, keeps every version and writes each step to a log that is never edited. The choices behind it are
[D-116 to D-125](../../DECISIONS.md#stage-21-transformation-and-investment).

## Why there is no AI model

A team that loses its money must be able to repeat the sum by hand. So the ranking is arithmetic with published weights, and each reason comes from the same rule that made the choice.

## Context

```mermaid
flowchart LR
  s27["Stage 27<br/>cost ledger"] --> rank
  s23["Stages 23 and 28<br/>counts of work"] --> pages["Benefits page"]
  subgraph app["Investment office, on this computer only"]
    rank["Rank 50 proposals"] --> fund["Fund what fits<br/>money, people, prerequisites"]
    fund --> case["Recommendation"]
    case --> version["Versions<br/>overrides with a reason"]
    pilot["Hotel pilot<br/>time, modelled cash"] --> review["Quarterly review"]
    docs["Invoices, statements,<br/>payroll records"] --> review
  end
  caio["Chief AI Officer"] -->|recommends| case
  com["Investment committee"] -->|changes, approves, declines| version
  div["Division"] -->|appeals| board["Board"]
  rev["Benefits reviewer"] -->|records| docs
  version --> out["exports/stage-21"]
  out --> s25["Stage 25<br/>funding limit"]
  out --> s30["Stage 30<br/>board page"]
```

## How the money is spent

1. Mandatory controls come first.
2. The others follow by points: 30% fit, 30% value, 20% readiness, 20% low risk. The weights are the author's choice.
3. Going down the list, a proposal gets its money if it fits in what is left, and in the engineer-weeks of its division. If not, the next one is tried.
4. A proposal whose prerequisite has no money is **blocked**. Its money goes to others, and the list is worked out again without it. If the list then reaches the prerequisite and funds it, the blocked one is next in line, before every lower place.
5. A started project without money is **cancelled**. The others are **deferred**.

**This rule does not look for the highest value.** After the cut, the best list by value would be worth $6,414,731 more over five years on these made-up numbers. Funding P-07 and P-06 first gives $3,445,633 of
that, and would stop eight others. The page and the [roadmap](ROADMAP.md#what-the-rule-costs) say so, and the committee can change single proposals with an override.

A ceiling that does not pay for the mandatory controls cannot be recommended.

## A decision

```mermaid
sequenceDiagram
  participant C as Chief AI Officer
  participant S as Server
  participant I as Investment committee
  participant D as Division
  participant B as Board
  C->>S: recommend the list for $35,000,000
  I->>S: fund P-06 first
  S-->>I: refused, it needs P-07
  I->>S: approve version 1
  D->>S: appeal for P-06
  B->>S: the decision stands, and why
```

An approval names a version. If the committee has changed the list meanwhile, or a running cost has changed, the approval is refused.

## Time, cash and proof

| Kind | Where it stands | Added to the others? |
|---|---|---|
| Time released | 440,000 hours, worth $15,400,000 | never |
| Modelled cash | 20% of that, $3,080,000 | never |
| Verified cash | the sum of the documents that the reviewer recorded | never. Empty means "not verified yet", not zero |
| Money for the 50 proposals | $50,000,000 or $35,000,000 | never with the pilot's own money |

A benefit is known by its process, its measure, its group of people and its period. The same one cannot be recorded twice: not in capitals, not with more spaces, and not as another kind.

**What this does not catch:** the same saving under other words, or with a second document number. The reviewer has to look.

## Data in and out

- **In:** [`cost_ledger`](../../../exports/stage-27/cost_ledger.json) and [`unit_costs`](../../../exports/stage-27/unit_costs.json) of Stage 27, with checksums. Three proposals run on the shared service, and their yearly cost comes from there by entry number.
  So the price rise is one entry, FIN-270006, and it is counted once. Counts of work come from the exports of Stage 23 and Stage 28.
- Without Stage 27's file the pages show a stand-in marked SIMULATED ONLY, and nothing can be recommended or approved on it. Without any of the three files the full demo stops.
- **Out:** seven files and a manifest in `exports/stage-21/`, with a schema each. Stage 25, a workforce planner that is not in this repository, reads `funding_limits.json`.

**What changed for Stage 25:** its funding limit stays $10,000,000 and every figure stays the same. Its manifest now names the real file, and no stand-in is left.

## What would change in production

| Today | In production |
|---|---|
| Made-up proposals and scores | one form for all teams, and scores by people who do not own the proposal |
| A benefits reviewer types in a document number | a link to the accounting system |
| Use of the assistant is an input | counts from the product, by department and never by person |
| One ceiling a year | money released step by step, after each review |
| One SQLite file, and a menu to pick a person | a database with access rights, and company sign-in |
