# Internal Plan Status (Current)

Last updated: 2026-03-04

This file tracks the refactor status at a planning level. The canonical API contract is:
- `docs/reference/api-reference.md`

## Objective

Bring all API routes, request fields, response fields, and naming conventions into one consistent contract with:
- pluralized route resources,
- consistent `num_<resource_plural>` + `<resource_plural>` list envelopes,
- canonical `*_id` and `*_ids` naming,
- required/optional validation behavior covered by tests.

## Implemented

- Route naming normalization:
  - `/enum_values` (replacing legacy `enumvalues` routes)
  - `/configurations/<id>/port_tuples`, `/scopes`, `/user_types`, `/copyright_entries`
  - `/objects/<object_id>/object_fields` (replacing legacy `/fields`)
  - `/switches/<switch_id>/dependencies` and `/objects/<object_id>/dependencies`

- Payload/schema normalization:
  - `enum_value_*`, `switch_*`, `switch_option_*`, `switch_action_*`
  - `bitfield_field_ids`, `object_field_ids`, `switch_option_ids`, `dependency_ids`
  - `conditional_tuple_id` / `conditional_tuple_ids`

- Consistent count keys:
  - `num_parsers`, `num_enums`, `num_enum_values`, `num_bitfields`,
    `num_bitfield_fields`, `num_objects`, `num_object_fields`, `num_switches`,
    `num_switch_options`, `num_switch_actions`, `num_dependencies`,
    `num_port_tuples`, `num_scopes`, `num_user_types`, `num_copyright_entries`

- Required/optional behavior aligned and tested, including:
  - parser configuration required fields,
  - switch/switch action required fields,
  - enum/enum value/bitfield/object field/dependency required fields.

- Documentation updated to canonical contract:
  - `docs/reference/api-reference.md` (full contract)
  - supporting index/model/validator pages now point to canonical reference.
  - `docs/demo-workbench.md` now includes a runner-backed selector for every endpoint demo and every collected pytest case.
  - `scripts/run-docs-workbench.sh` provides one-command docs/API/runner orchestration with clean shutdown.

## Verification

- Automated tests: `59 passed`.
- Docs build: `mkdocs build` succeeds.
- Demo runner output regenerated in `docs/demo-results.md` against current routes.
- Browser workbench now supports full test catalog + output inspection at `docs/demo-workbench.md`.

## Follow-up Guidance

- Any future API change must update:
  1. `api/blueprints/*` and serializers/validators,
  2. endpoint + validation tests,
  3. `docs/reference/api-reference.md`,
  4. regenerated `docs/demo-results.md` and `docs/test-results.md`.
