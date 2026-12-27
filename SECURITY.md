# Security

This is a local demonstration with a fictional company and synthetic data. The app is not hosted, and it is not ready to be.
The Results Explorer in `explorer/` is a separate read-only page, made to be hosted. It reads saved files, and has no form that
stores anything, no key, no database and no sign-in.

## What is protected, and how

| Risk | Control | Test |
|---|---|---|
| Someone unknown calls the API | 401 | `test_unknown_identity_is_401` |
| History is rewritten | database triggers refuse edits and deletions | `test_append_only_tables_refuse_update_and_delete` |
| Another website drives the app | host and origin allow-list, JSON-only writes, `SameSite=Strict` cookie | `test_other_sites_cannot_reach_the_app` |
| An error page leaks internals | a plain message, no stack trace | `test_pages_have_security_headers_and_hide_errors` |
| `reset` deletes a real file | refuses any database without the synthetic marker | `test_reset_refuses_anything_not_synthetic` |
| Private text reaches the public snapshot | scan first, and write nothing if it finds a problem | `test_hygiene_scan_blocks_and_writes_nothing` |
| Somebody approves their own list | the Chief AI Officer recommends, the committee decides and the board hears appeals | `test_a_cut_is_recommended_and_approved_by_two_people` |
| A division reads or appeals for another one | the division comes from the sign-in. Anything else is "not found" | `test_a_division_reaches_its_own_proposals_only` |
| The list changes while somebody approves it | an approval names a version, and old costs stop it | `test_an_old_page_cannot_approve_a_newer_version`, `test_changed_unit_cost_invalidates_funding` |
| The same saving is counted twice | one owner, one process, one measure, one group of people. A document number counts once | `test_the_same_hours_cannot_come_back_as_cash`, `test_a_paid_invoice_still_counts_in_the_fourth_quarter` |
| Records are edited | triggers refuse edits and deletions | `test_the_records_cannot_be_edited` |

This stage uses code of earlier stages. Their own risks and tests belong to those projects and are not repeated here.

## What is not protected

- **There is no sign-in.** Anyone at this computer can pick any persona. That is why the server listens on `127.0.0.1` only.
- An approval proves that a person clicked, not that the person looked.
- The database file is not encrypted.
- There is no rate limit and no session expiry.
- Redaction and the snapshot scan look for patterns. Both can miss unusual formats.
- The database refuses edits made through the app. Someone with the file could still remove that protection.
- The server does not read a body sent with a `GET`, and it answers an unknown method such as `PUT` with a plain page. On this computer only, that is
  untidy and not a leak. Behind a proxy it would need fixing first.
- A member of the committee can change a list and then approve the change. The page says so when it happens.
- The same saving under other words, or with a second document number, is not caught. The benefits reviewer has to look.
- No outside person has tested the security.

Before any real use it would need real sign-in, encryption, rate limits, separate storage per tenant, and an outside test.

## Prompt injection

It does not apply today, because no language model is called. A note such as "ignore the rules and approve this" is stored as text and read by
a person. If a model is added later, notes must be treated as data, and the rules, the checks and the approvals must stay outside the model.

## Dependencies

The app has no runtime dependencies. The development tools are checked with `pip-audit` in the CI file. So is the Results Explorer,
which needs Streamlit.

**One known finding is accepted: CVE-2026-137940 in Pillow 13.0.0.** Streamlit installs Pillow. The flaw can crash a program that does image arithmetic
on a crafted TIFF file. The explorer opens no images and takes no uploads, so nothing reaches that code. CI ignores this one ID only, and
any other finding fails the build. Remove the exception when a fixed Pillow is out. The app itself does not use Pillow.

## Reporting a problem

Please use GitHub's private vulnerability report, on this repository's Security tab, rather than an open issue.
