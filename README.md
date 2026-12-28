# The money for 50 AI proposals falls by 30%: who loses, why, and what the rule costs

> Published copy of a private working repository: Stage 21, with the earlier modules it uses. The history of the working repository is not included.

A company has $50,000,000 for AI projects. Then it has $35,000,000. This repository ranks 50 proposals with a published rule, gives each one a reason, and says what the rule itself costs. **30 proposals keep their
money. Number 3 on the list loses, because it needs a platform that got none.** The recommendations were drafted by an AI assistant from a plan that the owner approved on 2026-12-25, and they are pending the owner's review.

This is an independent case study. Meridian Global Group is fictional. **The 50 proposals, their scores and every dollar are made up, and no saving is verified.** All roles are simulated. Nothing here is employment history.

**No AI model is called anywhere in this repository, and no money moves.** The rules are ordinary code, and [this is why](docs/stages/21/ARCHITECTURE.md#why-there-is-no-ai-model).

**Demo video:** [watch it on the case study page](https://vamsialla.com/projects/transformation-investment.html#demo) (AI-narrated, 2:31, with captions and a transcript). To click through the steps yourself, use the [offline walkthrough](docs/stages/21/WALKTHROUGH.md).

**Live app:** not hosted. The app is a local demo, see [Run locally](#run-locally). The read-only [Results Explorer is live](https://stage21-investment-office-explorer.streamlit.app/) (free hosting: may take about 30 seconds to wake). It shows the saved results, and every headline figure has a Source button. Its code is in [`explorer/`](explorer/).
The investment office app itself is a local demo. Two commands start it, with nothing to install. See [Run locally](#run-locally).

![The cut: 37 proposals before, 30 after. Group forecasting is number 3 on the list and still loses.](docs/stages/21/screenshots/cut.png)

## At a glance

| | |
|---|---|
| Recommendation | Fund 30 of 50 proposals for $34,950,000 (synthetic · projected) |
| What the rule costs | the best list by value would be worth $6,414,731 more over five years. The rule goes by points, and it does not look for that list (synthetic · projected) |
| Savings | none is verified. The app says "not verified yet", and not zero |
| The hotel assistant | frees 440,000 hours a year and still loses 44% in its first year, if 20% of that time becomes cash (synthetic · projected) |
| Built with | Python standard library, SQLite, plain HTML. No runtime dependencies |
| AI used | none |
| Outside cost | $0 |
| Stage | 21 of a portfolio of simulated client projects |
| Tests | 191 passed: 124 unit, 14 contract, 37 integration, 9 browser, 7 explorer page |
| CI | eight jobs, once for each pull request and once for `main`: lint, tests and audit on Python 3.11 and 3.12, browser, Results Explorer, container, rebuild of the saved results, links, secret scan |
| Status | prototype, built and tested on one computer. No independent person has reviewed it. All rights reserved: you may read and fork it on GitHub. See [`LICENSE`](LICENSE) |

Built AI-assisted: an AI coding assistant (Claude Code) wrote much of the code, tests and documents from my brief. The [decisions](docs/DECISIONS.md) say which ones I have reviewed.

## Problem

Every sponsor says that their AI project saves money.

- When the money is cut, the loudest team often wins, and nobody can say why the others lost.
- One project may need another. Funding the first alone wastes the money.
- An hour saved is not a dollar saved.
- The same saving can be claimed twice, by two teams.

## What it does

1. **Ranks 50 proposals** with published weights. Mandatory controls come first.
2. **Funds what fits** in the money, in the engineer-weeks of each division, and only with what it needs. Each proposal gets a reason.
3. **Says what the rule costs.** An exact search finds the best list by value, and the page shows the difference.
4. **Keeps three kinds of benefit apart:** time, modelled cash and verified cash. They are never added. Only an invoice, a statement or a payroll record counts as verified.
5. **Separates the people.** The Chief AI Officer recommends, the committee decides, and a division can appeal to the board.
6. **Stops expansion** if less than half of the planned cash is verified at a quarterly review.

![The hotel pilot: 440,000 hours are worth 15,400,000 dollars of time, and the first-year return is minus 44%.](docs/stages/21/screenshots/pilot.png)

The screenshots come from the working repository, where the notice at the top also links to another project.

Start with the [roadmap](docs/stages/21/ROADMAP.md). Then read the [bridge from hours to cash](docs/stages/21/CFO_BRIDGE.md), the [cancellation memo](docs/stages/21/CANCELLATION_MEMO.md),
the [quarterly review](docs/stages/21/QUARTERLY_REVIEW.md) and the [review package](docs/stages/21/REVIEW_PACKAGE.md).

## Architecture

One Python process and one SQLite file. The rules are plain functions with exact arithmetic. Every step goes into a log that is never edited.

```mermaid
flowchart LR
  P["50 proposals, made up"] --> R["Rank by points"]
  C["Running costs of stage 27"] --> R
  R --> F["Fund what fits"]
  F --> K["Recommendation"]
  K --> D{"Committee decides"}
  D -->|changes one, with a reason| K
  D --> A["Appeal to the board"]
  T["Hotel pilot: hours"] --> B["Modelled cash"]
  B --> V{"Verified by a document?"}
  V -->|not yet| S["No expansion"]
```

**Files of earlier stages are here too, and only those that are needed.** Three proposals run on a shared AI service, and their running cost comes from Stage 27's ledger. The benefits page shows counts of work from
Stages 23 and 28. `demo` rebuilds that chain, so the modules that are really imported are included, unchanged except for one comment:

| Files | Come from | Why they are here |
|---|---|---|
| `s27_*.py` | a cost office for AI | its ledger holds the running costs and the vendor's price rise |
| `s23_*.py` | [Ledgerline](https://vamsialla.com/projects/reconciliation-product.html), a payment ledger | counts of work, and data for the stages below |
| `s28_*.py` | an operations desk | counts of work |
| `s29_*.py` | an assurance office | it sets the quality floor that Stage 27 uses |
| `s22_*.py` | a release gate | it submits the versions that Stage 29 judges |
| `s24_*.py` | [the dispute agent](https://vamsialla.com/projects/dispute-agent.html) | the release gate and the benefits page read its records |
| `s25_config.py` and `config/stage25.json` | a workforce planner | Stage 27 works out how many seats its costs leave |

Their pages, documents, reports and own tests are not here, apart from a few form and table helpers of Stage 27 in `meridian/web/pages_forms.py`. `s21_*.py` is this project.

More: [diagrams and data](docs/stages/21/ARCHITECTURE.md), [API contract](docs/API_CONTRACT.md), [decisions and reasons](docs/DECISIONS.md), [security](SECURITY.md).

## Results

Every figure comes from a file in [`reports/stage-21/`](reports/stage-21/). "Projected" means calculated from made-up inputs.

| What | Result | Label |
|---|---|---|
| Funded with $50,000,000 | 37 of 50, worth $33,313,153 over five years ([`portfolio.json`](reports/stage-21/portfolio.json)) | synthetic · projected |
| Funded with $35,000,000 | 30 of 50 for $34,950,000, worth $22,961,091 (the same file) | synthetic · projected |
| Proposals that lose their money | 7: one blocked, one cancelled, five deferred (the same file) | synthetic · projected |
| **Best list by value, for comparison** | 25 proposals, $29,375,822. **$6,414,731 more than the rule** (the same file) | synthetic · projected |
| The platform and the forecast first | $3,445,633 more than the rule, and eight others stop (the same file) | synthetic · projected |
| Hotel pilot, 20% of the time becomes cash | $3,080,000 of modelled cash for $5,500,000, a return of -44% ([`pilot.json`](reports/stage-21/pilot.json)) | synthetic · projected |
| The same with our own monthly counts | -66.87% (the same file) | synthetic · projected |
| **Verified cash** | **not verified yet** (the same file) | no document exists |
| A sponsor's claim of $15,000,000 | $2,000,000 is supported as cash. The rest went back (the same file) | synthetic · projected |
| Scenarios 01, 02 and 03 | 3 of 3 as expected ([`scenarios_observed.json`](reports/stage-21/scenarios_observed.json)) | synthetic · measured |

**This is a test of a rule, not a finding.** The author chose eight of the 50 proposals so that the cut has something to show. The other 42 come from a fixed random seed. With six sets of weights the same proposal
is blocked and the same one is cancelled, and 30 or 31 are funded. The author chose those sets too.

The rule also funds three proposals that do not pay back in five years and are not mandatory. A committee that wants value first should change the weights.

**Not measured yet:** any real proposal, any saving, any use by staff, and the speed of the pages.

## Design at scale

This section is a plan. The code runs on one computer.

**Model choice.** A team that loses its money must be able to repeat the sum by hand. So no model is used, and the cost of AI per 1,000 requests is $0.00. If a model ever helped, it would only draft the summary of a
proposal. The default would be Claude Haiku 5.5, tested on held-out cases first, with injection and refusal cases, because sponsors write the texts. It would never score or decide.

**Personal data and separate tenants.** The app holds amounts, departments and roles, and no names of staff. Use is counted by department and never by person. A division sees its own proposals only. At scale, each
company would get its own encrypted store and keys, and real sign-in would replace the demo personas.

**From 10,000 to 1 million users.** Here users are the people whose tools are counted. Few people decide, so the list of proposals stays small. None of the steps below is tested.

| Users | What changes |
|---|---|
| 10,000 | PostgreSQL, one form for all proposals, and counts from the product itself |
| 100,000 | verified cash read from the accounting system, with a reviewer for each division |
| 1 million | a store in each region, money released step by step, and counts worked out in the background |

**Monitoring and catching wrong answers.** Watch verified cash against the model, the share of people who use a tool, and overrides whose review date has come. An independent person should score some proposals again.
Nothing alerts anyone today. [Operations](docs/stages/21/OPERATIONS.md) lists the signals and limits.

**When it breaks.** Without Stage 27's costs, the app shows a stand-in marked SIMULATED ONLY and approves nothing. If a running cost changes while a list waits, it cannot be approved. If the committee changes the
list, an old page cannot approve it. Each of these has a test.

## Run locally

You need Python 3.11 or newer. The demo works offline and needs no install. From this folder:

```
python -m meridian demo         rebuild everything from the fixed seed
python -m meridian serve        open http://localhost:8023/investment
```

For a live run, use `python -m meridian demo --fresh` instead: the proposals are ranked, and nobody has recommended which to fund.

The [walkthrough](docs/stages/21/WALKTHROUGH.md) takes about ten minutes. To run the tests as well, set up the tools:

```
python -m venv .venv
.venv\Scripts\activate          (Windows)
source .venv/bin/activate       (macOS or Linux)
python -m pip install -e ".[dev]"
```

| Command | What it does |
|---|---|
| `python -m meridian test` | runs the tests |
| `python -m meridian scenarios` | runs scenarios 01 return below the plan, 02 funding cut, 03 people do not use it |
| `python -m meridian export` | writes the read-only snapshot to `dist/snapshot-21`, after a scan for private text |
| `python -m meridian reset` | deletes the synthetic database, and refuses any other file |
| `bash tools/rebuild.sh` | rebuilds every saved result and compares it byte for byte |

The browser tests also need:

```
python -m pip install -e ".[browser]"
python -m playwright install chromium
npm install --prefix . --no-save axe-core@4.14.1
```

Keep `--prefix .`: without it, npm may change packages in a parent folder.

To open the Results Explorer on your computer, in its own environment so the app stays free of dependencies:

```
python -m pip install -r explorer/requirements.txt
python -m streamlit run explorer/streamlit_app.py
```

It reads the saved files in `reports/stage-21/` and `exports/stage-21/`. It calls no model and saves nothing. A test fails if a figure on it differs from the saved report.

With Docker, `docker build -t investment-office .` and `docker run --rm investment-office` rebuild the results. The container does not serve the app.

## Limitations

- All 50 proposals, their scores, costs and benefits are made up. The author chose eight of them to test the rule.
- The rule does not find the most valuable list. After the cut it is $6,414,731 below it.
- No saving is verified. The demo has no invoice, because a made-up invoice would make a made-up saving look proven.
- The hours, the share that becomes cash and the use by staff are inputs. Nobody was counted.
- The weights, the 10% discount rate and the 50% rule for expansion are the author's choice.
- The app does not catch the same saving under other words, or with a second document number.
- A member of the committee can change a list and then approve the change.
- Personas are not sign-in. Do not put this on a network.
- It was tested in Chromium only. No screen-reader user has tested the pages.
- One person played every role, and nobody independent has reviewed the work.
- You can read this code, but it has no open-source licence ([`LICENSE`](LICENSE)). Please ask before reusing any of it.

Other work in this portfolio: [vamsialla.com/projects.html](https://vamsialla.com/projects.html).
