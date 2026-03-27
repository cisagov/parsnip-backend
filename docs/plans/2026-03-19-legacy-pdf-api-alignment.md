# Legacy PDF API Alignment Analysis

## Purpose

This document is a planning and alignment artifact, not a change proposal.

Its goal is to compare the original legacy API document in
`/home/christian/Downloads/ParsnipAPIDocumentationFinal-pdf.pdf`
against the current Parsnip backend so we can decide future schema/API work from a shared understanding.

This document should help us answer:

- What was the original documentation trying to model?
- Which parts of the current API are already aligned with that intent?
- Which differences are intentional improvements versus semantic mismatches?
- Which areas still need explicit product/architecture decisions before we change code?

## Scope

This analysis is based on:

- The legacy PDF, pages 1-49, extracted locally with `pdftotext`
- Current public docs in `docs/reference/api-reference.md`, `docs/reference/request-response-forms.md`, and `docs/reference/models.md`
- Current model/serializer shape in `api/models/*.py` and `api/serializers.py`

This document does **not** change the implementation.

## How To Read The Legacy PDF Safely

The PDF is useful, but it should not be treated as a literal contract.

It contains obvious copy/paste and naming errors, for example:

- Broken paths like `/parsers /<string:parser_name>`, `/ dependencies/<int:dependency_id>`, and `/dependencies /switch/<int:switch_id>`
- Singular/plural drift like `port_tuple` vs `port_tuples`, `enumvalues` vs `enum_values`, `copyright` vs `copyright_entries`
- Typo drift like `enun_notes`, `configuratioun`, and malformed field names such as `enum_log_value string`
- Reused descriptions that clearly do not match the route, like scope updates described as port-tuple edits
- Internal schema drift in the object-field pages where list responses use `object_field_*` names but create/update bodies switch to `object_*` names

Because of that, the PDF is best used as a source of **semantic intent**, not exact field/path spelling.

The most reliable signals in the PDF are the repeated structural patterns:

- A top-level resource endpoint exists for most resource types
- A nested parent route also exists for association and convenience creation
- Parent resources usually expose arrays of child IDs
- Many child resources can be created "with no association"
- Some resources are clearly references/associations, not owned children

## High-Level Mental Model From The PDF

The legacy document appears to describe a metadata-authoring API for protocol parsers.

### Parser Aggregate

The parser is the top-level aggregate. It owns or references:

- one configuration
- objects
- enums
- bitfields
- switches

This is visible on pages 1-3 and again in the parser nested routes for enums, bitfields, objects, and switches.

### Configuration Metadata

Configuration represents protocol-level metadata and registration details:

- entry point
- transport/layer flags
- Ethernet protocol number
- version and descriptions
- conversion/signature/gitignore assets
- attached port tuples
- attached scopes
- attached user types
- attached copyright

This is described on pages 3-13.

### Reusable Definition Types

Enums and bitfields are reusable definitions:

- enums describe value tables
- bitfields describe packed bit layouts

They are top-level resources and can also be attached to parsers.

### Parseable Structure Types

Objects represent parseable structures/messages. Object fields describe the structure of those objects and can themselves have:

- inputs
- until conditionals
- conditional fields
- conditional tuples

This is the most nested part of the model and spans pages 24-39.

### Dispatch Types

Switches appear to model branching/dispatch:

- a switch has options
- an option points to an action
- the action appears to describe what type/reference/scope to resolve next

This is described on pages 40-46.

### Dependencies

Dependencies appear to be cross-resource context inputs, not ordinary child records:

- they are top-level resources
- they can be attached to objects
- they can be attached to switches

This is described on pages 46-49.

## Cross-Cutting Design Intent In The PDF

Across the PDF, the repeated design pattern is:

1. A resource can usually exist as a top-level record.
2. A parent can list, create, attach, and detach that resource through a nested route.
3. The parent response usually carries the child IDs.
4. The nested route is the authoritative association surface.

That pattern strongly suggests the original API was conceptually aiming for **parent-managed association semantics**, even where the backend later stored foreign keys on the child side.

## Alignment Summary

| Domain | Legacy Intent | Current State | Alignment |
| --- | --- | --- | --- |
| Parser and parser membership | Parser owns sets of objects/enums/bitfields/switches plus one configuration | Current API still models parser this way | Strong |
| Configuration associations | Configuration manages scopes, port tuples, user types, and copyright | Mostly aligned, but copyright semantics are still ambiguous | Partial |
| Enums and enum values | Parent enum owns enum-value membership; enum values can also exist top-level | Current API now matches this well | Strong |
| Bitfields and bitfield fields | Parent bitfield owns bitfield-field membership; fields can exist top-level | Current API now matches this well | Strong |
| Objects and object fields | Parent object appears to own field membership; fields can exist top-level | Current API surface mostly says this, but persistence/child payloads still leak parent tracking in related areas | Partial |
| Inputs / conditionals / tuples | Parent-managed nested collections under object fields and conditional fields | Current API still accepts child-side parent IDs on top-level create bodies | Partial |
| Switches and switch options | Parent switch appears to own option membership; options can exist top-level | Current API surface supports both, but implementation still stores `switch_id` on the option | Partial |
| Switch actions | Switch options reference actions | Current API still models this as an explicit reference via `action_id` | Strong |
| Dependencies | Top-level reference resources attached to objects or switches | Current API still models them this way | Strong |
| Scope model | PDF has configuration-managed scopes by name | Current API adds resource-level `scope_id` for enums/bitfields/objects/switches | Intentional modern extension |

## Domain-By-Domain Comparison

## 1. Parsers And Configuration

### Legacy PDF Intent

Pages 1-13 describe the parser as the main aggregate root:

- parser has `configuration_id`
- parser has `object_ids`, `enum_ids`, `switch_ids`, `bitfield_ids`
- configuration is managed through `/parsers/<parser_name>/configuration`
- configuration owns associated scopes, port tuples, user types, and copyright

### Current Alignment

The current API still follows that overall shape:

- parser remains the aggregate root
- parser still lists associated object/enum/bitfield/switch IDs
- configuration is still linked directly from parser
- configuration associations still exist as dedicated nested routes

### Intentional Improvements

The current API improves the surface by:

- normalizing plural route names
- standardizing `*_id` and `*_ids`
- cleaning up the response container names
- auto-ensuring a `general` scope exists for a configuration

### Open Question

The biggest unresolved issue here is copyright semantics.

The PDF implies configuration has a **single** copyright:

- configuration responses show `copyright_id`
- `/configuration/<configuration_id>/copyright` returns a single object shape

The current implementation is mixed:

- the main configuration response still exposes a singular `copyright_id`
- but the nested route is pluralized as `/configurations/<configuration_id>/copyright_entries`
- and the model relationship is list-like

This looks like a real semantic question, not just naming cleanup.

## 2. Scopes

### Legacy PDF Intent

The PDF treats scopes as configuration-managed named records:

- `/scopes`
- `/scopes/<id>`
- `/configuration/<configuration_id>/scope`

That suggests scopes originally existed as reusable names within a configuration context.

### Current Alignment

The current API still keeps configuration-managed scopes, but it also extends the model by introducing `scope_id` on:

- enums
- bitfields
- objects
- switches

### Interpretation

This is **not** directly in the legacy PDF, but it is a coherent extension.

The PDF already uses string-based scope concepts in multiple places:

- configuration scopes
- `object_field_reference_scope`
- `switch_action_scope`
- dependency `scope`

So moving major reusable resources to explicit `scope_id` references is a reasonable modernization rather than a contradiction.

### Current Source-Of-Truth Position

Resource-level `scope_id` for enums, bitfields, objects, and switches should be treated as an intentional modern design decision.

## 3. Enums And Enum Values

### Legacy PDF Intent

Pages 13-18 strongly suggest:

- enums are top-level resources
- enums can also be attached to parsers
- enum values are top-level resources
- enum values can also be created/attached under a parent enum
- enum responses carry arrays of enum-value IDs

This is a clear parent-managed association pattern.

### Current Alignment

Current API is now strongly aligned:

- enum responses use `enum_value_ids`
- enum values do not need a parent ID in their payload
- nested enum-value routes manage association from the parent side

### Conclusion

Enums are a good example of how to interpret the legacy PDF:

- keep the semantic shape
- ignore the stale field spelling
- prefer parent-owned association semantics

## 4. Bitfields And Bitfield Fields

### Legacy PDF Intent

Pages 18-24 mirror the enum pattern:

- bitfields are top-level resources
- bitfields can be attached to parsers
- bitfield fields are top-level resources
- nested bitfield routes manage association and convenience creation
- bitfield responses carry field IDs

### Current Alignment

Current API is now strongly aligned:

- bitfield responses use `bitfield_field_ids`
- bitfield-field payloads do not accept `bitfield_id`
- bitfield-field payloads do not accept `field_scope`
- nested routes manage association from the parent bitfield side

### Conclusion

Bitfields are another good reference implementation for the intended pattern.

## 5. Objects And Object Fields

### Legacy PDF Intent

Pages 24-30 suggest:

- objects are top-level resources
- objects can be attached to parsers
- objects expose arrays of object-field IDs
- object fields are top-level resources
- object fields can be created with no association
- object fields can also be created/attached under an object

This again reads as parent-managed association semantics.

### Current Alignment

Current API surface is fairly close:

- object responses expose `object_field_ids`
- there are dedicated nested object-field routes
- there is a top-level `/object_fields` resource

### Current Mismatch

The deeper implementation still looks more child-side than the PDF’s semantic pattern:

- `ObjectField` still stores `object_id`
- deleting an object currently behaves according to child-FK ownership rules rather than pure association-table semantics

This is one of the main remaining areas where the API surface and persistence model are not fully aligned.

### Important Ambiguity: `dependency_ids` On Object Fields

The legacy PDF includes dependency IDs in object-field payloads on pages 27-30.

But the same PDF also defines dependency association routes at the object/switch level on pages 46-49:

- `/dependencies/switch/<switch_id>`
- `/dependencies/object/<object_id>`

That means the PDF itself is internally inconsistent here.

The current backend still reflects that ambiguity:

- object-field docs include `dependency_ids`
- but dependencies are actually attached through object/switch association routes
- object-field detail currently inherits dependency IDs from the parent object context

### Current Source-Of-Truth Position

Object ownership of object fields looks intended.

Object-field ownership of dependencies does **not** look clearly intended.

Before further refactors, we should explicitly decide whether `dependency_ids` belong in object-field request/response shapes at all.

## 6. Inputs, Until Conditionals, Conditional Fields, And Conditional Tuples

### Legacy PDF Intent

Pages 31-39 keep repeating the same structure:

- nested parent route exists
- top-level child resource also exists
- top-level `POST` creates the child with no association
- nested route can create, attach, and detach children under the parent

That pattern applies to:

- inputs under object fields
- until conditionals under object fields
- conditional fields under object fields
- conditional tuples under conditional fields

### Current Alignment

Current route structure still matches the PDF closely.

### Current Mismatch

Current request schemas still allow child-side parent IDs on standalone create bodies:

- `object_field_id` on inputs
- `object_field_id` on until conditionals
- `object_field_id` on conditional fields
- `conditional_field_id` on conditional tuples

This is functionally workable, but it is not the cleanest reading of the legacy design.

If we interpret the PDF semantically, the more consistent shape is:

- top-level create makes a standalone child
- nested route creates under parent
- parent association routes attach/detach existing child records

### Current Source-Of-Truth Position

These resources appear to be the next strongest candidates for parent-owned association cleanup, if we decide to continue that direction.

## 7. Switches, Switch Options, And Switch Actions

### Legacy PDF Intent

Pages 40-46 describe:

- switches as top-level resources and parser-attached resources
- switch responses containing arrays of option IDs
- switch options as top-level resources and nested resources under switches
- switch options pointing to actions by ID
- switch actions as separate top-level resources
- a dedicated `/switch_options/<option_id>/switch_action` association route

This indicates two different relationship types:

- `Switch -> SwitchOption` looks like parent-owned membership
- `SwitchOption -> SwitchAction` looks like a normal reference/association

### Current Alignment

Current API mostly follows that model:

- switch responses use `switch_option_ids`
- switch actions are still separate resources
- switch options still point to actions using `action_id`

### Current Mismatch

The remaining inconsistency is the same one seen in the object family:

- the API surface implies parent-managed switch-option membership
- but implementation still stores `switch_id` on `SwitchOption`

### Current Source-Of-Truth Position

`SwitchOption.action_id` looks intentional and should remain a reference.

`Switch -> SwitchOption` still looks like a strong candidate for parent-owned association semantics.

## 8. Dependencies

### Legacy PDF Intent

Dependencies look different from the other child collections.

The PDF treats them as:

- top-level resources
- attachable to objects
- attachable to switches

There is no dedicated nested ownership tree under object fields.

### Current Alignment

Current API still models dependencies as attachable reference resources:

- top-level CRUD exists
- object association routes exist
- switch association routes exist

### Conclusion

Dependencies should currently be interpreted as **intentional associations**, not child-owned collections under object fields.

## What Looks Fully Aligned

These areas already seem semantically aligned with the legacy design once naming cleanup is taken into account:

- parser as aggregate root
- parser membership for objects/enums/bitfields/switches
- configuration association pattern for scopes, port tuples, and user types
- enum ownership of enum values
- bitfield ownership of bitfield fields
- switch-option reference to switch actions
- dependency association to objects and switches

## What Looks Like Intentional Modernization

These differences from the PDF seem good and should not be treated as regressions:

- pluralized route names
- normalized `*_id` and `*_ids`
- current resource naming like `enum_values`, `bitfield_fields`, `object_fields`, `switch_options`
- explicit `scope_id` on enums, bitfields, objects, and switches
- automatic defaulting to a `general` scope when omitted

## What Still Looks Ambiguous Or Unsettled

These are the main unresolved design questions before more code changes:

1. Should configuration copyright be singular in semantics, or truly plural?
2. Should object-field payloads continue to expose `dependency_ids`, or should dependencies be kept strictly at the object/switch association level?
3. Should object-field descendants move fully to parent-owned association semantics, matching the PDF’s repeated nested-route pattern?
4. Should switch options move fully to parent-owned association semantics, while keeping `action_id` as a normal reference?

## Recommended Source-Of-Truth Principles For Future Work

Until we decide otherwise, future changes should follow these principles:

1. Treat the PDF as semantic guidance, not literal spelling.
2. Preserve the modern pluralized route names and normalized `*_id` / `*_ids` fields.
3. Prefer parent-managed association semantics when the PDF shows:
   - top-level child resources
   - nested attach/detach routes
   - parent responses carrying child ID arrays
4. Keep explicit references where the PDF clearly models a separate relationship:
   - parser membership
   - object/switch dependencies
   - switch-option action linkage
5. Treat resource-level `scope_id` as an intentional modern extension.
6. Avoid adding new child-side parent ID payloads unless we explicitly decide that a relationship is truly child-owned.

## Suggested Decision Sequence

To reduce churn, the next design decisions should probably happen in this order:

1. Decide the intended semantics of configuration copyright.
2. Decide whether `dependency_ids` should remain in object-field shapes.
3. Decide whether `Object -> ObjectField` should become fully parent-owned semantically and structurally.
4. Decide whether `ObjectField -> Input`, `ObjectField -> UntilConditional`, `ObjectField -> ConditionalField`, and `ConditionalField -> ConditionalTuple` should follow that same pattern.
5. Decide whether `Switch -> SwitchOption` should become fully parent-owned semantically and structurally.

## Bottom Line

The legacy PDF was noisy, but it was not directionless.

Its clearest design pattern is:

- parent resources expose child ID collections
- top-level child resources can often exist independently
- nested routes manage association and convenience creation

The current backend already aligns well with that pattern for parsers, enums, bitfields, dependencies, and switch actions.

The biggest remaining places where the implementation still appears semantically unfinished are:

- object/object-field descendants
- switch/switch-option ownership
- copyright singular-vs-plural semantics
- dependency exposure in object-field payloads

That should be the basis for any future schema/API cleanup.
