# API contract

Version 1. The server is [`meridian/web/server.py`](../meridian/web/server.py). It listens on `127.0.0.1` only, and all data is synthetic. Other projects
read the [export files](../exports/stage-21/), not this API. Money is in whole US cents, in fields that end in `_minor`. Rates are in basis points, in fields that end in `_bp`.

## Identity

Send `X-Meridian-User: <user id>`. Pages use a `persona` cookie instead. The IDs are in
[`config/identities.json`](../config/identities.json). They are simulated personas, **not authentication**.

## Stage 21, transformation and investment

Addresses begin with `/api/v1/stage21`. The group's Chief AI Officer, investment committee, transformation director, benefits reviewer and board get in. A division reaches only its own proposals. Amounts are whole cents.
[`test_s21_pipeline.py`](../tests/integration/test_s21_pipeline.py) checks this part over HTTP.

| Route | Who | Body |
|---|---|---|
| `GET /portfolio?scenario=`, `/people?division=&engineer_weeks=`, `/pilot?adoption_bp=&cash_bp=`, `/benefits`, `/cases`, `/cases/{id}`, `/export` | the five roles above | none |
| `GET /mine` | a division's reviewer | none |
| `POST /scenarios` | Chief AI Officer, committee | `changes`: `portfolio_ceiling_minor`, `vendor_price_change_bp` (0, or the change that Stage 27 booked) |
| `POST /recommendations` | Chief AI Officer | `action_key`, `scenario_id`, `reason` |
| `POST /decisions/{id}` | committee, not the person who recommended | `action_key`, `version`, `outcome` (`approved`, `declined`), `reason`. 409 if the version is old or a running cost changed |
| `POST /decisions/{id}/override` | committee | `action_key`, `proposal`, `action` (`fund`, `drop`), `reason`, `review_date`. Makes a new version. 409 if the rule cannot do it |
| `POST /decisions/{id}/appeal` | a division's reviewer | `action_key`, `proposal`, `text` |
| `POST /decisions/{id}/answer` | board | `action_key`, `about`, `outcome` (`stands`, `look again`), `message` |
| `POST /benefits` | Chief AI Officer, transformation director | `action_key`, `owner`, `type`, `process`, `metric`, `population`. 409 if it is there already |
| `POST /observations` | benefits reviewer | `action_key`, `benefit_id`, `kind`, `document`, `amount_minor`. Cash only, each document once |
| `POST /reviews` | benefits reviewer | `action_key`, `quarter`, `note` |

Export: `exports/stage-21/`. Stage 25 reads `funding_limits.json`. Stage 30 reads `funding_decision.json`, `portfolio_summary.json` and `pilot_bridge.json`.

## Answers and errors

Errors look like `{"error": {"code": "...", "message": "..."}}`.

| Status | Code | Meaning | What the caller should do |
|---|---|---|---|
| 200 | | read, or a repeat of a finished action | nothing |
| 201 | | a new action was recorded | keep the receipt |
| 400 | `invalid_request`, `invalid_scenario` | bad field, value or JSON | fix it, then send a new action key |
| 401 | `unknown_identity` | no known identity | send one |
| 403 | `not_allowed` | wrong role, tenant or customer, or not independent | another person must act |
| 403 | `not_local` | wrong host name or origin | use `localhost` |
| 404 | `not_found` | no such case, report or address | check the ID |
| 409 | `action_key_conflict` | the key was used for a different request | send a new key |
| 409 | `invalid_state` | the case is not in a state that allows this | read the case again |
| 500 | `server_error` | our fault. Nothing was saved | send the same key again |

`GET /api/v1/health` answers anyone on this computer with `status`, `version` and the number of cases. `POST /session` switches persona.
