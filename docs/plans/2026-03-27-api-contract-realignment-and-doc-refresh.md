# API Contract Realignment And Docs Refresh Implementation Plan

> **For Claude:** REQUIRED SUB-SKILL: Use superpowers:executing-plans to implement this plan task-by-task.

## Execution Status

- Status: Completed on 2026-03-27
- Tracking note: The implementation shipped as a single coordinated contract-alignment pass across blueprints, validators, serializers, schema metadata, generated OpenAPI, Scalar seeded examples, demo fixtures, and regression tests.

### Completed Workstreams

- [x] Migrated parser-scoped routes from `parser_name` path identity to `parser_id`.
- [x] Removed redundant `POST /parsers/{parser_id}` and aligned parser create/update semantics.
- [x] Added top-level `/configurations` collection/item CRUD and reworked parser-to-configuration association behavior.
- [x] Removed child-side `configuration_id` ownership from root create routes for configuration-owned resources and aligned nested association routes.
- [x] Renamed generic resource item params like `{id}` to resource-specific identifiers in the affected routes and docs.
- [x] Tightened required-field validation for user types, enums, enum values, bitfields, bitfield fields, objects, until conditionals, conditional fields, and switch option updates.
- [x] Removed parent-tracking payload fields where the parent should own the association, including `enum_id`, `object_field_id`, `conditional_field_id`, `configuration_id`, `object_id`, `switch_id`, and `dependency_ids` in the affected create/update routes.
- [x] Moved dependency ownership to dedicated object/switch association tables and dedicated dependency-association endpoints.
- [x] Updated generated OpenAPI, Scalar examples, Markdown reference docs, demo fixtures, and demo runner content to match the live API contract.
- [x] Replaced placeholder route descriptions with purpose-driven descriptions in Yoda style, followed by normal descriptions in parentheses.

### Verification Summary

- [x] Targeted pytest contract suite passed: `50 passed`
- [x] OpenAPI consistency audit passed: `scripts/audit_openapi_consistency.py`
- [x] Scalar prefill validation passed with zero failures: `179/179`
- [x] Validation report refreshed: `docs/scalar-prefill-validation.md`

**Goal:** Realign the Parsnip API contract with the requested parser/configuration ownership model, tighten required-field validation, and fully refresh Scalar/OpenAPI plus written docs to match the live implementation.

**Architecture:** This change is primarily an API-contract refactor across Flask blueprints, validators, serializers, generated OpenAPI metadata, Scalar seeded examples, and regression tests. The safest approach is to land it in contract-focused slices: first parser/configuration routing and ownership, then configuration-owned child resources, then enum/bitfield/object/switch validation and child-association cleanup, and finally regenerate every documentation artifact from the updated API.

**Tech Stack:** Flask, SQLAlchemy, PostgreSQL/Alembic baseline schema, pytest + requests integration tests, generated OpenAPI/Scalar docs, seeded demo fixtures, Markdown reference docs

---

### Task 1: Parser Identity Migration And Parser CRUD Cleanup

**Files:**
- Modify: `api/blueprints/parsers.py`
- Modify: `api/blueprints/enums.py`
- Modify: `api/blueprints/bitfields.py`
- Modify: `api/blueprints/objects.py`
- Modify: `api/blueprints/switches.py`
- Modify: `api/serializers.py`
- Modify: `scripts/seed_scalar_examples.py`
- Modify: `scripts/generate_openapi.py`
- Modify: `test/parsers/test_parsers_endpoints.py`
- Modify: `test/enums/test_enums_parser_scoped.py`
- Modify: `test/bitfields/test_bitfields_endpoints.py`
- Modify: `test/objects/test_objects_endpoints.py`
- Modify: `test/roundtrip/test_switches_roundtrip.py`
- Modify: `test/scopes/test_resource_scope_assignment.py`
- Modify: `demo_tests/demo_runner.py`
- Modify: `demo_tests/_fixtures.py`
- Modify: `docs/reference/api-reference.md`
- Modify: `docs/reference/request-response-forms.md`
- Modify: `docs/reference/blueprints.md`

**Step 1: Write the failing tests**
- Change parser-scoped route tests to use `/parsers/<int:parser_id>` everywhere parser resources are addressed by path.
- Add a parser CRUD test that `POST /parsers` requires `parser_name`.
- Add a parser CRUD test that `POST /parsers/{parser_id}` no longer exists.
- Add a parser update test that `PUT /parsers/{parser_id}` accepts optional `parser_name`.

**Step 2: Run targeted tests to verify failure**
- Run: `.venv/bin/pytest test/parsers/test_parsers_endpoints.py test/enums/test_enums_parser_scoped.py test/bitfields/test_bitfields_endpoints.py test/objects/test_objects_endpoints.py test/scopes/test_resource_scope_assignment.py -q`
- Expected: failures on parser path params, removed redundant route behavior, and parser update payload expectations.

**Step 3: Write minimal implementation**
- Convert parser-scoped route helpers from parser-name lookup to parser-id lookup.
- Keep `parser_name` as resource data, but stop using it as the URL identity.
- Remove `POST /parsers/{parser_id}` entirely.
- Allow `PUT /parsers/{parser_id}` to update `parser_name` optionally while preserving existing association update behavior.

**Step 4: Run verification**
- Run the targeted suite again.
- Run: `.venv/bin/pytest test/parsers test/enums test/bitfields test/objects test/scopes -q`

**Step 5: Refresh docs and examples for this slice**
- Update generated path templates, request examples, and human reference docs from `{parser_name}` to `{parser_id}`.

**Step 6: Commit**
- `git commit -m "refactor(parsers): migrate parser-scoped routes to parser ids"`

### Task 2: Top-Level Configuration CRUD And Parser/Configuration Association Semantics

**Files:**
- Modify: `api/blueprints/parsers.py`
- Modify: `api/blueprints/configuration_associations.py`
- Modify: `api/serializers.py`
- Modify: `api/validators.py`
- Modify: `api/models/configuration.py`
- Modify: `test/availability/test_configurations_availability.py`
- Modify: `test/roundtrip/test_configurations_roundtrip.py`
- Modify: `test/configuration_associations/test_configuration_associations.py`
- Modify: `test/validation/test_required_optional_fields.py`
- Modify: `demo_tests/endpoint_parsers_configuration.py`
- Modify: `demo_tests/demo_runner.py`
- Modify: `scripts/seed_scalar_examples.py`
- Modify: `scripts/generate_openapi.py`
- Modify: `docs/reference/api-reference.md`
- Modify: `docs/reference/request-response-forms.md`
- Modify: `docs/reference/models.md`
- Modify: `docs/reference/blueprints.md`

**Step 1: Write the failing tests**
- Add coverage for `GET /configurations`, `POST /configurations`, `GET /configurations/{configuration_id}`, `PUT /configurations/{configuration_id}`, and `DELETE /configurations/{configuration_id}`.
- Add tests that parser configuration routes now behave as:
- `GET /parsers/{parser_id}/configuration` returns the linked configuration object.
- `POST /parsers/{parser_id}/configuration` creates and associates a new configuration.
- `PUT /parsers/{parser_id}/configuration` requires `configuration_id` and only associates an existing configuration.
- `DELETE /parsers/{parser_id}/configuration` removes the parser-to-configuration association without deleting the configuration record.
- Add a test that `GET /configurations` returns `num_of_configurations`.

**Step 2: Run targeted tests to verify failure**
- Run: `.venv/bin/pytest test/availability/test_configurations_availability.py test/roundtrip/test_configurations_roundtrip.py test/configuration_associations/test_configuration_associations.py test/validation/test_required_optional_fields.py -q`

**Step 3: Write minimal implementation**
- Add collection and item configuration endpoints under `/configurations`.
- Rework parser configuration routes so parser association is separate from configuration CRUD.
- Keep configuration response fields aligned with the existing configuration object shape.
- Preserve automatic `general` scope creation when a configuration is created.

**Step 4: Run verification**
- Run the targeted suite again.
- Run: `.venv/bin/pytest test/configuration_associations test/availability/test_configurations_availability.py test/roundtrip/test_configurations_roundtrip.py -q`

**Step 5: Refresh docs and examples for this slice**
- Add `/configurations` and `/configurations/{configuration_id}` to OpenAPI, Scalar examples, route index, request/response forms, and model docs.

**Step 6: Commit**
- `git commit -m "feat(configurations): add top-level configuration CRUD"`

### Task 3: Configuration-Owned Resource Contract Cleanup

**Files:**
- Modify: `api/blueprints/configuration_associations.py`
- Modify: `api/serializers.py`
- Modify: `api/validators.py`
- Modify: `api/models/configuration.py`
- Modify: `test/configuration_associations/test_configuration_associations.py`
- Modify: `test/impacted/test_delete_impacts.py`
- Modify: `test/validation/test_required_optional_fields.py`
- Modify: `demo_tests/endpoint_configuration_port_tuple.py`
- Modify: `demo_tests/endpoint_configuration_scope.py`
- Modify: `demo_tests/endpoint_configuration_user_types.py`
- Modify: `demo_tests/endpoint_configuration_copyright.py`
- Modify: `scripts/seed_scalar_examples.py`
- Modify: `scripts/generate_openapi.py`
- Modify: `docs/reference/api-reference.md`
- Modify: `docs/reference/request-response-forms.md`
- Modify: `docs/reference/models.md`

**Step 1: Write the failing tests**
- Add tests that root `POST /port_tuples`, `POST /scopes`, `POST /user_types`, and `POST /copyright_entries` reject child-side `configuration_id` ownership.
- Add tests that nested `POST /configurations/{configuration_id}/port_tuples` and analogous routes own creation/association.
- Add tests that `GET /copyright_entries` includes `configuration_id`.
- Add tests that `/copyright_entries/{copyright_id}`, `/port_tuples/{port_tuple_id}`, `/scopes/{scope_id}`, and `/user_types/{user_type_id}` replace generic `{id}` in routing/docs behavior.
- Add a delete-copyright test that the response includes both `impacted_parser_names` and `impacted_configurations`.

**Step 2: Run targeted tests to verify failure**
- Run: `.venv/bin/pytest test/configuration_associations/test_configuration_associations.py test/impacted/test_delete_impacts.py test/validation/test_required_optional_fields.py -q`

**Step 3: Write minimal implementation**
- Rename generic ID routes and handlers to resource-specific ID names.
- Remove child-side configuration ownership from root create payloads.
- Ensure nested configuration routes are the only create/attach mechanism for configuration-owned resources.
- Tighten user-type validation so `type_name`, `function_name`, and `return_type` are required where requested, including nested configuration creation.
- Return impacted configurations plus impacted parsers when deleting copyright entries.

**Step 4: Run verification**
- Run the targeted suite again.
- Run: `.venv/bin/pytest test/configuration_associations test/impacted/test_delete_impacts.py -q`

**Step 5: Refresh docs and examples for this slice**
- Update all request forms and OpenAPI examples to remove root `configuration_id` ownership fields and to show the renamed path params.

**Step 6: Commit**
- `git commit -m "refactor(config): align configuration-owned resource contracts"`

### Task 4: Enum And Bitfield Required-Field Alignment

**Files:**
- Modify: `api/blueprints/enums.py`
- Modify: `api/blueprints/bitfields.py`
- Modify: `api/validators.py`
- Modify: `test/validation/test_required_optional_fields.py`
- Modify: `test/enums/test_enums_optional_fields.py`
- Modify: `test/enumvalues/test_enumvalues_endpoints.py`
- Modify: `test/bitfields/test_bitfields_endpoints.py`
- Modify: `scripts/seed_scalar_examples.py`
- Modify: `scripts/generate_openapi.py`
- Modify: `docs/reference/api-reference.md`
- Modify: `docs/reference/request-response-forms.md`
- Modify: `docs/reference/models.md`

**Step 1: Write the failing tests**
- Add tests that parser-scoped enum creation, root enum creation, and enum update all require `enum_name`, `enum_reference`, `enum_notes`, `enum_size`, and `enum_endianness`.
- Add tests that nested and root enum-value creation/update require `enum_value_note`.
- Add tests that root enum-value creation rejects `enum_id`.
- Add tests that bitfield create/update require `bitfield_name`, `bitfield_size`, `bitfield_endianness`, `bitfield_reference`, and `bitfield_note`.
- Add tests that nested and root bitfield-field creation/update require the full set of bitfield-field properties, not just the current minimum.

**Step 2: Run targeted tests to verify failure**
- Run: `.venv/bin/pytest test/validation/test_required_optional_fields.py test/enums test/enumvalues test/bitfields -q`

**Step 3: Write minimal implementation**
- Tighten validators and route-level required-fields to match the requested JIRA/API contract.
- Keep child ownership on enums and bitfields parent-side only.
- Update examples and response docs accordingly.

**Step 4: Run verification**
- Run the targeted suite again.
- Run: `.venv/bin/pytest test/enums test/enumvalues test/bitfields test/validation/test_required_optional_fields.py -q`

**Step 5: Refresh docs and examples for this slice**
- Replace the now-outdated “minimal required fields” docs for enum/bitfield resources everywhere they appear.

**Step 6: Commit**
- `git commit -m "fix(contract): align enum and bitfield required fields"`

### Task 5: Object Routes, Dependency Ownership, And Parser-Scoped Object Contracts

**Files:**
- Modify: `api/models/objects.py`
- Modify: `api/models/dependencies.py`
- Modify: `api/models/__init__.py`
- Modify: `api/blueprints/objects.py`
- Modify: `api/blueprints/dependencies.py`
- Modify: `api/serializers.py`
- Modify: `api/validators.py`
- Modify: `api/migrations/versions/0001_initial_schema.py`
- Modify: `test/schema/test_core_schema.py`
- Modify: `test/objects/test_objects_endpoints.py`
- Modify: `test/roundtrip/test_dependencies_roundtrip.py`
- Modify: `test/validation/test_required_optional_fields.py`
- Modify: `test/impacted/test_delete_impacts.py`
- Modify: `scripts/seed_scalar_examples.py`
- Modify: `scripts/generate_openapi.py`
- Modify: `docs/reference/api-reference.md`
- Modify: `docs/reference/request-response-forms.md`
- Modify: `docs/reference/models.md`

**Step 1: Write the failing tests**
- Add schema assertions for dependency association tables that link dependencies to objects and switches instead of carrying ownership through unrelated resource payloads.
- Add tests that `POST /parsers/{parser_id}/objects` requires all object fields except `object_field_ids` and `scope_id`.
- Add tests that `POST /parsers/{parser_id}/objects`, `POST /objects`, `POST /object_fields`, and `POST /objects/{object_id}/object_fields` reject `dependency_ids`.
- Add tests that dependencies are only managed via `/objects/{object_id}/dependencies`, `/switches/{switch_id}/dependencies`, and `/dependencies`.

**Step 2: Run targeted tests to verify failure**
- Run: `.venv/bin/pytest test/schema/test_core_schema.py test/objects/test_objects_endpoints.py test/roundtrip/test_dependencies_roundtrip.py test/validation/test_required_optional_fields.py -q`

**Step 3: Write minimal implementation**
- Remove dependency ownership from object and object-field create/update payloads.
- Add or update association-table-backed dependency ownership for objects and switches as needed by the requested contract.
- Keep serializer output consistent with the new ownership model.

**Step 4: Run verification**
- Run the targeted suite again.
- Run: `.venv/bin/pytest test/objects test/roundtrip/test_dependencies_roundtrip.py test/schema/test_core_schema.py -q`

**Step 5: Refresh docs and examples for this slice**
- Remove every `dependency_ids` example from non-dependency endpoints in OpenAPI, reference docs, and seeded Scalar examples.

**Step 6: Commit**
- `git commit -m "refactor(objects): move dependency ownership to dedicated association routes"`

### Task 6: Object Child Ownership And Conditional/Until Validation Cleanup

**Files:**
- Modify: `api/models/objects.py`
- Modify: `api/models/dependencies.py`
- Modify: `api/models/__init__.py`
- Modify: `api/blueprints/objects.py`
- Modify: `api/serializers.py`
- Modify: `api/validators.py`
- Modify: `api/migrations/versions/0001_initial_schema.py`
- Modify: `test/schema/test_core_schema.py`
- Modify: `test/objects/test_objects_endpoints.py`
- Modify: `test/conditionals/test_conditionals_endpoints.py`
- Modify: `test/impacted/test_delete_impacts.py`
- Modify: `test/validation/test_required_optional_fields.py`
- Modify: `scripts/seed_scalar_examples.py`
- Modify: `scripts/generate_openapi.py`
- Modify: `docs/reference/api-reference.md`
- Modify: `docs/reference/request-response-forms.md`
- Modify: `docs/reference/models.md`

**Step 1: Write the failing tests**
- Add tests that `POST /inputs` rejects `object_field_id`.
- Add tests that `POST /until_conditionals` rejects `object_field_id`.
- Add tests that `POST /conditional_fields` rejects `object_field_id`.
- Add tests that `POST /conditional_tuples` rejects `conditional_field_id`.
- Add tests that nested routes own these associations instead.
- Add tests that `minus` is optional on nested and root until-conditional create.
- Add tests that `PUT /until_conditionals/{until_id}` requires `condition_type` and `indicator`.
- Add tests that nested and root conditional-field create require `conditional_tuple_ids`.
- Add tests that `PUT /conditional_fields/{conditional_id}` requires both `conditional_and` and `conditional_or`.

**Step 2: Run targeted tests to verify failure**
- Run: `.venv/bin/pytest test/objects/test_objects_endpoints.py test/conditionals/test_conditionals_endpoints.py test/validation/test_required_optional_fields.py test/schema/test_core_schema.py -q`

**Step 3: Write minimal implementation**
- Move input, conditional-field, until-conditional, and conditional-tuple ownership to parent association routes only.
- Tighten validators and nested/root handlers to reflect the required field changes.
- Keep impacted-delete reporting working for the new ownership layout.

**Step 4: Run verification**
- Run the targeted suite again.
- Run: `.venv/bin/pytest test/objects test/conditionals test/impacted/test_delete_impacts.py -q`

**Step 5: Refresh docs and examples for this slice**
- Remove child-side parent IDs from request forms and add the new required arrays/fields where applicable.

**Step 6: Commit**
- `git commit -m "refactor(objects): make field children parent-owned and align validators"`

### Task 7: Switch Option Contract Fixes

**Files:**
- Modify: `api/blueprints/switches.py`
- Modify: `api/validators.py`
- Modify: `test/validation/test_required_optional_fields.py`
- Modify: `test/roundtrip/test_switches_roundtrip.py`
- Modify: `test/impacted/test_delete_impacts.py`
- Modify: `scripts/seed_scalar_examples.py`
- Modify: `scripts/generate_openapi.py`
- Modify: `docs/reference/api-reference.md`
- Modify: `docs/reference/request-response-forms.md`

**Step 1: Write the failing tests**
- Add a test that `PUT /switch_options/{option_id}` requires both `switch_option_value` and `action_id`.
- Add a regression test that the route updates the linked action when `action_id` changes.

**Step 2: Run targeted tests to verify failure**
- Run: `.venv/bin/pytest test/validation/test_required_optional_fields.py test/roundtrip/test_switches_roundtrip.py test/impacted/test_delete_impacts.py -q`

**Step 3: Write minimal implementation**
- Update switch-option validation and handler behavior so `action_id` is accepted and required on option updates.
- Keep the dedicated `/switch_options/{option_id}/switch_action` route consistent or simplify it if needed, without regressing existing behaviors.

**Step 4: Run verification**
- Run the targeted suite again.
- Run: `.venv/bin/pytest test/roundtrip/test_switches_roundtrip.py test/validation/test_required_optional_fields.py -q`

**Step 5: Refresh docs and examples for this slice**
- Update OpenAPI examples and request forms so switch-option update includes `action_id`.

**Step 6: Commit**
- `git commit -m "fix(switches): require action ids on switch option updates"`

### Task 8: Scalar/OpenAPI Route Purpose Rewrite And Documentation Regeneration

**Files:**
- Modify: `scripts/generate_openapi.py`
- Modify: `scripts/seed_scalar_examples.py`
- Modify: `docs/reference/api-reference.md`
- Modify: `docs/reference/request-response-forms.md`
- Modify: `docs/reference/models.md`
- Modify: `docs/reference/blueprints.md`
- Modify: `docs/index.md`
- Regenerate: `docs/openapi.json`
- Regenerate: `docs/scalar-prefill-validation.md`
- Regenerate: `docs/demo-results.md`
- Regenerate: `docs/demo-results-formatted.md`

**Step 1: Write the failing tests or checks**
- Add or update assertions in docs-related tests/scripts so generated operation descriptions no longer contain the placeholder strings:
- `Prefilled request examples are validated against current API-required fields...`
- `Route discovered from Flask blueprint registration.`
- Add a docs-generation check that every operation description now includes a Yoda-style purpose line plus a normal parenthetical explanation.

**Step 2: Run targeted validation to verify failure**
- Run: `PYTHONPATH=api .venv/bin/python scripts/generate_openapi.py --output /tmp/parsnip-openapi.json`
- Run: `rg -n "Prefilled request examples|Route discovered from Flask blueprint registration" /tmp/parsnip-openapi.json docs/reference`
- Expected: hits before the generator is updated.

**Step 3: Write minimal implementation**
- Replace the generic operation descriptions with explicit route-purpose text.
- Format the first sentence humorously in Yoda style and append the normal explanation in parentheses.
- Make sure the new route inventory, request bodies, required fields, and path params all match the implemented API.

**Step 4: Regenerate docs**
- Run: `PYTHONPATH=api .venv/bin/python scripts/generate_openapi.py --output docs/openapi.json`
- Run: `./scripts/run-scalar-prefill-validation.sh`
- Run: `./scripts/run-demo-markdown.sh`

**Step 5: Verify regenerated docs**
- Run: `rg -n "Prefilled request examples|Route discovered from Flask blueprint registration" docs/openapi.json docs/reference docs/scalar-prefill-validation.md`
- Expected: no matches.

**Step 6: Commit**
- `git commit -m "docs(api): regenerate scalar and reference docs for updated contract"`

### Task 9: Final Verification And Consistency Sweep

**Files:**
- Modify any touched files needed to resolve final regressions.
- Review all changed files in `api/`, `test/`, `demo_tests/`, `scripts/`, and `docs/`.

**Step 1: Run the full verification suite**
- Run: `.venv/bin/pytest -q`
- Run: `PYTHONPATH=api .venv/bin/python scripts/audit_openapi_consistency.py`
- Run: `./scripts/run-scalar-prefill-validation.sh`
- Run: `./scripts/run-demo-markdown.sh`

**Step 2: Fix any regressions**
- Patch API handlers, validators, serializers, seeded docs examples, or reference docs until all checks are green.

**Step 3: Sanity-check the generated contract**
- Spot-check `/parsers/{parser_id}`, `/configurations`, `/configurations/{configuration_id}`, `/copyright_entries/{copyright_id}`, `/user_types/{user_type_id}`, `/port_tuples/{port_tuple_id}`, `/scopes/{scope_id}`, and the object child routes in `docs/openapi.json`.

**Step 4: Final review**
- Confirm every requested change from the user list is either implemented or explicitly called out as not feasible.
- Confirm written docs and Scalar docs match each other.

**Step 5: Commit**
- `git commit -m "test(api): verify contract realignment end to end"`
