# Parent-Owned Child Associations Implementation Plan

> **For Claude:** REQUIRED SUB-SKILL: Use superpowers:executing-plans to implement this plan task-by-task.

**Goal:** Remove child-side parent tracking for nested ownership resources so only the parent records child associations.

**Architecture:** Each ownership case replaces the child foreign key with a parent-owned association table that enforces single-parent membership through a unique child constraint. Root child resources remain standalone CRUD resources, while nested parent routes create, attach, list, and detach those children without storing the parent id on the child itself.

**Tech Stack:** Flask, SQLAlchemy, Alembic baseline migration, pytest, generated OpenAPI/Scalar docs, demo fixtures/scripts

---

### Task 1: Enum Owns EnumValue

**Files:**
- Modify: `api/models/enums.py`
- Modify: `api/models/__init__.py`
- Modify: `api/blueprints/enums.py`
- Modify: `api/validators.py`
- Modify: `api/migrations/versions/0001_initial_schema.py`
- Modify: `test/enumvalues/test_enumvalues_endpoints.py`
- Modify: `test/enums/test_enums_optional_fields.py`
- Modify: `test/impacted/test_delete_impacts.py`
- Modify: `test/schema/test_core_schema.py`
- Modify: `scripts/seed_scalar_examples.py`
- Modify: `scripts/generate_openapi.py`
- Modify: `docs/reference/request-response-forms.md`
- Modify: `docs/reference/api-reference.md`
- Modify: `docs/reference/models.md`

**Step 1: Write the failing tests**
- Add a schema assertion that `enum_values` no longer has `enum_id` and that `enum_value_associations` exists.
- Add an API test that `POST /enum_values` rejects `enum_id`.
- Add an API test that deleting an enum does not delete associated enum values.

**Step 2: Run targeted tests to verify failure**
- Run: `.venv/bin/pytest test/schema/test_core_schema.py test/enumvalues/test_enumvalues_endpoints.py test/impacted/test_delete_impacts.py -q`
- Expected: failures referencing `enum_id` ownership and missing association-table schema.

**Step 3: Write minimal implementation**
- Replace `EnumValue.enum_id` with `enum_value_associations`.
- Make nested enum routes attach/detach through the parent association only.
- Keep root `/enum_values` standalone and reject `enum_id` in its payload.
- Preserve enum values when enums are deleted.

**Step 4: Run verification**
- Run: `.venv/bin/pytest test/schema/test_core_schema.py test/enumvalues/test_enumvalues_endpoints.py test/enums/test_enums_optional_fields.py test/impacted/test_delete_impacts.py test/validation/test_required_optional_fields.py -q`
- Run: `.venv/bin/pytest -q`

**Step 5: Refresh docs and examples**
- Regenerate OpenAPI, Scalar validation artifacts, and demo artifacts after the code is green.

**Step 6: Commit**
- `git add api/models/enums.py api/models/__init__.py api/blueprints/enums.py api/validators.py api/migrations/versions/0001_initial_schema.py test/enumvalues/test_enumvalues_endpoints.py test/enums/test_enums_optional_fields.py test/impacted/test_delete_impacts.py test/schema/test_core_schema.py scripts/seed_scalar_examples.py scripts/generate_openapi.py docs/reference/request-response-forms.md docs/reference/api-reference.md docs/reference/models.md docs/openapi.json docs/openapi-example-state.json docs/scalar-prefill-validation.md docs/demo-results.md docs/demo-results-formatted.md`
- `git commit -m "refactor(enums): make enum values parent-owned"`

### Task 2: Object Owns ObjectField

**Files:**
- Modify: `api/models/objects.py`
- Modify: `api/models/__init__.py`
- Modify: `api/blueprints/objects.py`
- Modify: `api/migrations/versions/0001_initial_schema.py`
- Modify: `test/objects/*.py`
- Modify: `test/schema/test_core_schema.py`
- Modify: `scripts/seed_scalar_examples.py`
- Modify: `scripts/generate_openapi.py`
- Modify: `docs/reference/request-response-forms.md`
- Modify: `docs/reference/api-reference.md`
- Modify: `docs/reference/models.md`

**Step 1: Write the failing tests**
- Assert `object_fields` no longer stores `object_id`.
- Assert root object-field payloads reject `object_id`.
- Assert deleting an object preserves standalone object fields.

**Step 2: Run targeted tests to verify failure**
- Run: `.venv/bin/pytest test/objects test/schema/test_core_schema.py -q`

**Step 3: Write minimal implementation**
- Replace `ObjectField.object_id` with a parent-owned association table.
- Keep `/object_fields` standalone, and keep `/objects/<id>/object_fields` as the ownership API.

**Step 4: Run verification**
- Run targeted object tests, then `.venv/bin/pytest -q`.

**Step 5: Refresh docs and examples**
- Update generated docs, reference docs, demos, and seeded examples.

**Step 6: Commit**
- `git commit -m "refactor(objects): make object fields parent-owned"`

### Task 3: ObjectField Owns Input

**Files:**
- Modify: `api/models/dependencies.py`
- Modify: `api/models/__init__.py`
- Modify: `api/blueprints/objects.py`
- Modify: `api/migrations/versions/0001_initial_schema.py`
- Modify: `test/objects/*.py`
- Modify: `test/schema/test_core_schema.py`
- Modify: `scripts/seed_scalar_examples.py`
- Modify: `scripts/generate_openapi.py`
- Modify: `docs/reference/*.md`

**Step 1: Write the failing tests**
- Assert `inputs` no longer stores `object_field_id`.
- Assert root input payloads reject `object_field_id`.
- Assert deleting an object field preserves standalone inputs.

**Step 2: Run targeted tests to verify failure**
- Run: `.venv/bin/pytest test/objects test/schema/test_core_schema.py -q`

**Step 3: Write minimal implementation**
- Move input ownership to an object-field association table.

**Step 4: Run verification**
- Run targeted object-field/input tests, then `.venv/bin/pytest -q`.

**Step 5: Refresh docs and examples**
- Update generated docs, reference docs, demos, and seeded examples.

**Step 6: Commit**
- `git commit -m "refactor(inputs): make inputs parent-owned"`

### Task 4: ObjectField Owns ConditionalField

**Files:**
- Modify: `api/models/objects.py`
- Modify: `api/models/__init__.py`
- Modify: `api/blueprints/objects.py`
- Modify: `api/migrations/versions/0001_initial_schema.py`
- Modify: `test/objects/*.py`
- Modify: `test/schema/test_core_schema.py`
- Modify: `scripts/seed_scalar_examples.py`
- Modify: `scripts/generate_openapi.py`
- Modify: `docs/reference/*.md`

**Step 1: Write the failing tests**
- Assert `conditional_fields` no longer stores `object_field_id`.
- Assert root conditional-field payloads reject `object_field_id`.
- Assert deleting an object field preserves standalone conditional fields.

**Step 2: Run targeted tests to verify failure**
- Run: `.venv/bin/pytest test/objects test/schema/test_core_schema.py -q`

**Step 3: Write minimal implementation**
- Move conditional-field ownership to an object-field association table.

**Step 4: Run verification**
- Run targeted conditional-field tests, then `.venv/bin/pytest -q`.

**Step 5: Refresh docs and examples**
- Update generated docs, reference docs, demos, and seeded examples.

**Step 6: Commit**
- `git commit -m "refactor(conditions): make conditional fields parent-owned"`

### Task 5: ObjectField Owns UntilConditional

**Files:**
- Modify: `api/models/objects.py`
- Modify: `api/models/__init__.py`
- Modify: `api/blueprints/objects.py`
- Modify: `api/migrations/versions/0001_initial_schema.py`
- Modify: `test/objects/*.py`
- Modify: `test/schema/test_core_schema.py`
- Modify: `scripts/seed_scalar_examples.py`
- Modify: `scripts/generate_openapi.py`
- Modify: `docs/reference/*.md`

**Step 1: Write the failing tests**
- Assert `until_conditionals` no longer stores `object_field_id`.
- Assert root until-conditional payloads reject `object_field_id`.
- Assert deleting an object field preserves standalone until conditionals.

**Step 2: Run targeted tests to verify failure**
- Run: `.venv/bin/pytest test/objects test/schema/test_core_schema.py -q`

**Step 3: Write minimal implementation**
- Move until-conditional ownership to an object-field association table.

**Step 4: Run verification**
- Run targeted until-conditional tests, then `.venv/bin/pytest -q`.

**Step 5: Refresh docs and examples**
- Update generated docs, reference docs, demos, and seeded examples.

**Step 6: Commit**
- `git commit -m "refactor(conditions): make until conditionals parent-owned"`

### Task 6: ConditionalField Owns ConditionalTuple

**Files:**
- Modify: `api/models/objects.py`
- Modify: `api/models/__init__.py`
- Modify: `api/blueprints/objects.py`
- Modify: `api/migrations/versions/0001_initial_schema.py`
- Modify: `test/objects/*.py`
- Modify: `test/schema/test_core_schema.py`
- Modify: `scripts/seed_scalar_examples.py`
- Modify: `scripts/generate_openapi.py`
- Modify: `docs/reference/*.md`

**Step 1: Write the failing tests**
- Assert `conditional_tuples` no longer stores `conditional_field_id`.
- Assert root tuple payloads reject `conditional_field_id`.
- Assert deleting a conditional field preserves standalone tuples.

**Step 2: Run targeted tests to verify failure**
- Run: `.venv/bin/pytest test/objects test/schema/test_core_schema.py -q`

**Step 3: Write minimal implementation**
- Move conditional-tuple ownership to a conditional-field association table.

**Step 4: Run verification**
- Run targeted conditional-tuple tests, then `.venv/bin/pytest -q`.

**Step 5: Refresh docs and examples**
- Update generated docs, reference docs, demos, and seeded examples.

**Step 6: Commit**
- `git commit -m "refactor(conditions): make conditional tuples parent-owned"`

### Task 7: Switch Owns SwitchOption

**Files:**
- Modify: `api/models/switches.py`
- Modify: `api/models/__init__.py`
- Modify: `api/blueprints/switches.py`
- Modify: `api/migrations/versions/0001_initial_schema.py`
- Modify: `test/switches/*.py`
- Modify: `test/schema/test_core_schema.py`
- Modify: `scripts/seed_scalar_examples.py`
- Modify: `scripts/generate_openapi.py`
- Modify: `docs/reference/*.md`

**Step 1: Write the failing tests**
- Assert `switch_options` no longer stores `switch_id`.
- Assert root switch-option payloads reject `switch_id`.
- Assert deleting a switch preserves standalone switch options.

**Step 2: Run targeted tests to verify failure**
- Run: `.venv/bin/pytest test/switches test/schema/test_core_schema.py -q`

**Step 3: Write minimal implementation**
- Replace `SwitchOption.switch_id` with a parent-owned association table.
- Keep `action_id` intact because it is a separate reference, not parent ownership.

**Step 4: Run verification**
- Run targeted switch tests, then `.venv/bin/pytest -q`.

**Step 5: Refresh docs and examples**
- Update generated docs, reference docs, demos, and seeded examples.

**Step 6: Commit**
- `git commit -m "refactor(switches): make switch options parent-owned"`

### Task 8: Final Consistency Pass

**Files:**
- Modify: `docs/reference/*.md`
- Modify: `docs/openapi.json`
- Modify: `docs/openapi-example-state.json`
- Modify: `docs/scalar-prefill-validation.md`
- Modify: `docs/demo-results.md`
- Modify: `docs/demo-results-formatted.md`

**Step 1: Run all verification**
- Run: `.venv/bin/pytest -q`
- Run: `./scripts/run-scalar-prefill-validation.sh`
- Run: `./scripts/parsnip.sh demo`

**Step 2: Review associations vs references**
- Confirm parser links, dependencies, and `SwitchOption.action_id` still behave as intentional references.

**Step 3: Final docs sanity-check**
- Verify there are no stale child-side parent fields in reference docs or generated examples.

**Step 4: Commit**
- `git commit -m "docs(api): refresh parent-owned child association artifacts"`
