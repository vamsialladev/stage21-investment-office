# Decisions

How this repository was built, and why. The simulated business decisions are separate records, in `exports/stage-21/decisions.json`.

An AI coding assistant (Claude Code) drafted these. The owner approved D-01 to D-06, D-19 and D-23 on 2026-12-21, and decided D-75 on 2026-12-25. No review of
D-56 to D-60 is on record. The part about this stage says what the owner has reviewed there. Numbers follow the private working repository, so there are gaps. The missing ones are about other stages.

## Core

**D-01. Standard library only, one process, one SQLite file.** The app has no runtime dependencies. A reader can run it
offline with Python alone. The cost is a hand-written router and HTML templates. Revisit if a second service or more
than one writer is needed.

**D-02. State is the last event, never a separate field.** A restart recovers every case from the log. Database triggers
refuse edits and deletions on the append-only tables. The cost is that listing cases needs a join.

**D-03. Money is whole cents, rounded once, half away from zero.** Ratios stay exact until display. This keeps the two
$5,250 results equal instead of nearly equal.

**D-04. A simulated clock.** Nothing in the demo reads the real time, so two runs give identical files. Speed is the
exception. It is measured by `bench` and kept in its own report.

**D-05. Personas, not sign-in.** The app has a fixed list of identities to show who may do what, and each stage adds its own. This is not authentication, so
the server binds to this computer only and refuses any other host name.

**D-06. The manifest names the last commit that changed an input.** An export cannot contain the hash of the commit that
stores it. `code_dirty` says whether uncommitted changes were present.

**D-19. Notes are redacted before they are stored.** Email addresses, account numbers and phone numbers are removed first, so
they never reach the log or the exports. It works by pattern and can miss unusual formats.

**D-23. The snapshot is scanned before it is written.** Any finding blocks the whole export. The scan is pattern-based, so a
person should still read public files.

## Code that several stages share

**D-56. One list of stages.** The commands, server, snapshot and CI named Stages 23 and 24 one by one. Eight more stages would have edited the same lines, often
at the same time. A new stage now adds one entry to `meridian/stages/index.py` and its own files. We did not build a plugin system that finds stages
by itself: a list is easier to read, and the order matters, because each stage reads what earlier ones exported.

**D-57. The shared levers live in a child of the baseline.** A funding cut and a vendor price rise must change several stages under one scenario ID. The baseline
holds Ledgerline's assumptions and is never edited, so `SCN-FY27-GROUP` is its child. It must keep the baseline's seed, period, currency and boundary.

**D-75. Four statuses, and a note for made-up inputs.** A status is measured, projected, target or unverified. A planning input that somebody made up is
"unverified" with the note "assumption". It is not a fifth status. The publication scan lets "unverified" into a public file only with that note, in every file type.
Any other unverified figure still stops the snapshot. The owner decided this on 2026-12-25.

**D-58. One evidence ID holds one result.** `store` used to replace a record that had changed, which could turn an invalidated result back into a current
one. Now a new result needs a new ID. The demos rebuild from an empty database, so nothing else had to change.

**D-59. The group office is a tenant of its own.** Governance, assurance and the board belong to no division. Their people read published exports. The server
refuses them any division's case, like any other tenant.

**D-60. The verified total says what it left out.** A withdrawn saving stays in the ledger and stops counting. A smaller total with no explanation would look
like a mistake, so the answer lists each entry it skipped and the reason. Time, cash and revenue are never summed together.

## Stage 21, transformation and investment

The owner approved the plan on 2026-12-25. An AI coding assistant (Claude Code) made the choices below while building. They and the four recommendations, DEC-210001 to DEC-210004, are
**drafted by AI, pending Vamsi's review**.

**D-116. The rule goes down a ranking. It does not look for the highest value.** *(Drafted by AI, pending Vamsi's review.)* People can check a ranking by hand. It has a price: after the cut, the best list by value would be worth $6,414,731 more, and
funding P-07 and P-06 first is $3,445,633 of that. The page, the roadmap and DEC-210002 say so.

**D-117. Eight proposals were chosen by the author and marked.** *(Drafted by AI, pending Vamsi's review.)* The other 42 come from a fixed random seed. Without the eight the cut would have nothing to show, so the result is a test of the rule and no finding.

**D-118. A blocked proposal gives its money back.** *(Drafted by AI, pending Vamsi's review.)* The list is then worked out again without it, because the money may pay for its prerequisite. If it does, the blocked one is next in line. When too little is left for it, the reason says that, and not that the prerequisite got nothing.

**D-119. Time, modelled cash and verified cash are three fields.** *(Drafted by AI, pending Vamsi's review.)* They are never added. Nothing verified is shown as "not verified yet" and not as zero.

**D-120. The Chief AI Officer recommends, the committee decides and the board hears appeals.** *(Drafted by AI, pending Vamsi's review.)* The benefits reviewer owns no benefit. An override makes a new version, and the place on the list stays visible.

**D-121. Only the price change that Stage 27 booked can be tried.** *(Drafted by AI, pending Vamsi's review.)* So this stage cannot invent a second one. The entry number travels with the figure.

**D-122. The pilot has its own money.** *(Drafted by AI, pending Vamsi's review.)* Its $5,500,000 is not part of the $50,000,000, and the two are never added.

**D-123. The demo has no invoice.** *(Drafted by AI, pending Vamsi's review.)* A made-up invoice would make a made-up saving look proven. The app can record one, and the tests do.

**D-124. Expansion stops below half of the modelled cash.** *(Drafted by AI, pending Vamsi's review.)* Half is the author's choice. It leaves room for savings that arrive late.

**D-125. No return is shown when there are two.** *(Drafted by AI, pending Vamsi's review.)* If the flows change sign more than once, a yearly return is not unique. The app says that and shows the value at 10%.

## About this public copy

A script builds it from the private repository: this stage's files, one commit, and no history. This stage reads what earlier ones published, and its code uses some of
theirs. So the modules that are really imported are here too, unchanged except for one comment: Stage 27 (a cost office, whose ledger holds the running costs), Stage 23 (a payment ledger) and Stage 28 (an operations desk), whose counts of work are shown. Stage 27 needs Stages 22, 24 and 29, so they are here as well. Of Stage 25 (a workforce planner) only its settings are here, for the number of seats. Their pages, documents, reports and own tests are not. The saved results come
out the same to the byte. The cost: `code_revision` in the exports names a commit that a reader cannot look up.
