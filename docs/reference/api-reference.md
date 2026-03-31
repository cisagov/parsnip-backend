# API Reference

Scalar, backed by `docs/openapi.json`, is the canonical endpoint-by-endpoint contract. This page is the repo-maintained overview of the route structure, ownership model, and the contract changes completed in the March 27, 2026 alignment pass.

## Core Conventions

- Parser-scoped routes use `parser_id`, not `parser_name`.
- Item routes use resource-specific path params such as `port_tuple_id`, `scope_id`, `user_type_id`, and `copyright_id`.
- Collection responses follow the `num_<plural>` + `<plural>` pattern.
- Nested association routes follow a consistent pattern:
  - `GET`: list or retrieve currently associated records
  - `POST`: create a new child record and associate it
  - `PUT`: associate an existing child record
  - `DELETE`: remove an association
- Root child-resource create routes do not carry parent IDs when the parent already owns the association.

## Contract Changes Completed

- Removed `POST /parsers/{parser_id}`. Parser creation is only `POST /parsers`.
- Added top-level configuration CRUD:
  - `GET /configurations`
  - `POST /configurations`
  - `GET /configurations/{configuration_id}`
  - `PUT /configurations/{configuration_id}`
  - `DELETE /configurations/{configuration_id}`
- Kept `/parsers/{parser_id}/configuration`, but changed semantics:
  - `GET`: retrieve the parser’s associated configuration
  - `POST`: create a configuration and associate it
  - `PUT`: associate an existing configuration by `configuration_id`
  - `DELETE`: remove the association
- Renamed generic `{id}` item routes to resource-specific names for:
  - `port_tuples`
  - `scopes`
  - `user_types`
  - `copyright_entries`
- Added `configuration_id` to copyright-entry list/detail responses.
- Added `impacted_configurations` to `DELETE /copyright_entries/{copyright_id}`.
- Removed child-side parent tracking from root create routes:
  - `enum_id` from `POST /enum_values`
  - `object_field_id` from `POST /inputs`
  - `object_field_id` from `POST /conditional_fields`
  - `conditional_field_id` from `POST /conditional_tuples`
  - `object_field_id` from `POST /until_conditionals`
  - `configuration_id` from root `port_tuples`, `scopes`, `user_types`, `copyright_entries`
- Removed `dependency_ids` from object and object-field create/update flows.
- Moved dependency ownership to dedicated object/switch association routes only.

## Root And Health

| Route | Methods | Purpose |
| --- | --- | --- |
| `/` | `GET` | API banner and quick links |
| `/health` | `GET` | Service health status |

## Parsers And Configurations

| Route | Methods | Purpose |
| --- | --- | --- |
| `/parsers` | `GET`, `POST` | List parsers and create a parser |
| `/parsers/{parser_id}` | `GET`, `PUT`, `DELETE` | Retrieve, update, or delete a parser |
| `/configurations` | `GET`, `POST` | List all configurations or create a standalone configuration |
| `/configurations/{configuration_id}` | `GET`, `PUT`, `DELETE` | Retrieve, update, or delete a configuration |
| `/parsers/{parser_id}/configuration` | `GET`, `POST`, `PUT`, `DELETE` | Retrieve, create+associate, associate existing, or disassociate a configuration for a parser |

## Parser-Scoped Core Resources

| Route | Methods | Purpose |
| --- | --- | --- |
| `/parsers/{parser_id}/enums` | `GET`, `POST`, `PUT`, `DELETE` | List parser enums, create+associate a new enum, associate an existing enum, or disassociate an enum |
| `/parsers/{parser_id}/bitfields` | `GET`, `POST`, `PUT`, `DELETE` | List parser bitfields, create+associate a new bitfield, associate an existing bitfield, or disassociate a bitfield |
| `/parsers/{parser_id}/objects` | `GET`, `POST`, `PUT`, `DELETE` | List parser objects, create+associate a new object, associate an existing object, or disassociate an object |
| `/parsers/{parser_id}/switches` | `GET`, `POST`, `PUT`, `DELETE` | List parser switches, create+associate a new switch, associate an existing switch, or disassociate a switch |

## Global Resource CRUD

| Route | Methods | Purpose |
| --- | --- | --- |
| `/enums` | `GET`, `POST` | List or create enums |
| `/enums/{enum_id}` | `GET`, `PUT`, `DELETE` | Retrieve, update, or delete an enum |
| `/enum_values` | `GET`, `POST` | List or create enum values |
| `/enum_values/{value_id}` | `GET`, `PUT`, `DELETE` | Retrieve, update, or delete an enum value |
| `/bitfields` | `GET`, `POST` | List or create bitfields |
| `/bitfields/{bitfield_id}` | `GET`, `PUT`, `DELETE` | Retrieve, update, or delete a bitfield |
| `/bitfield_fields` | `GET`, `POST` | List or create bitfield fields |
| `/bitfield_fields/{field_id}` | `GET`, `PUT`, `DELETE` | Retrieve, update, or delete a bitfield field |
| `/objects` | `GET`, `POST` | List or create objects |
| `/objects/{object_id}` | `GET`, `PUT`, `DELETE` | Retrieve, update, or delete an object |
| `/object_fields` | `GET`, `POST` | List or create object fields |
| `/object_fields/{field_id}` | `GET`, `PUT`, `DELETE` | Retrieve, update, or delete an object field |
| `/inputs` | `GET`, `POST` | List or create standalone inputs |
| `/inputs/{input_id}` | `GET`, `PUT`, `DELETE` | Retrieve, update, or delete an input |
| `/conditional_fields` | `GET`, `POST` | List or create standalone conditional fields |
| `/conditional_fields/{conditional_id}` | `GET`, `PUT`, `DELETE` | Retrieve, update, or delete a conditional field |
| `/conditional_tuples` | `GET`, `POST` | List or create standalone conditional tuples |
| `/conditional_tuples/{tuple_id}` | `GET`, `PUT`, `DELETE` | Retrieve, update, or delete a conditional tuple |
| `/until_conditionals` | `GET`, `POST` | List or create standalone until conditionals |
| `/until_conditionals/{until_id}` | `GET`, `PUT`, `DELETE` | Retrieve, update, or delete an until conditional |
| `/switches` | `GET`, `POST` | List or create switches |
| `/switches/{switch_id}` | `GET`, `PUT`, `DELETE` | Retrieve, update, or delete a switch |
| `/switch_options` | `GET`, `POST` | List or create switch options |
| `/switch_options/{option_id}` | `GET`, `PUT`, `DELETE` | Retrieve, update, or delete a switch option |
| `/switch_actions` | `GET`, `POST` | List or create switch actions |
| `/switch_actions/{action_id}` | `GET`, `PUT`, `DELETE` | Retrieve, update, or delete a switch action |
| `/dependencies` | `GET`, `POST` | List or create dependencies |
| `/dependencies/{dependency_id}` | `GET`, `PUT`, `DELETE` | Retrieve, update, or delete a dependency |
| `/port_tuples` | `GET`, `POST` | List or create standalone port tuples |
| `/port_tuples/{port_tuple_id}` | `GET`, `PUT`, `DELETE` | Retrieve, update, or delete a port tuple |
| `/scopes` | `GET`, `POST` | List or create standalone scopes |
| `/scopes/{scope_id}` | `GET`, `PUT`, `DELETE` | Retrieve, update, or delete a scope |
| `/user_types` | `GET`, `POST` | List or create standalone user types |
| `/user_types/{user_type_id}` | `GET`, `PUT`, `DELETE` | Retrieve, update, or delete a user type |
| `/copyright_entries` | `GET`, `POST` | List or create standalone copyright entries |
| `/copyright_entries/{copyright_id}` | `GET`, `PUT`, `DELETE` | Retrieve, update, or delete a copyright entry |

## Nested Child Ownership Routes

| Route | Methods | Purpose |
| --- | --- | --- |
| `/enums/{enum_id}/enum_values` | `GET`, `POST`, `PUT`, `DELETE` | Manage enum-to-enum-value associations |
| `/bitfields/{bitfield_id}/bitfield_fields` | `GET`, `POST`, `PUT`, `DELETE` | Manage bitfield-to-bitfield-field associations |
| `/objects/{object_id}/object_fields` | `GET`, `POST`, `PUT`, `DELETE` | Manage object-to-object-field associations |
| `/object_fields/{field_id}/inputs` | `GET`, `POST`, `PUT`, `DELETE` | Manage object-field-to-input associations |
| `/object_fields/{field_id}/conditional_fields` | `GET`, `POST`, `PUT`, `DELETE` | Manage object-field-to-conditional-field associations |
| `/conditional_fields/{conditional_id}/conditional_tuples` | `GET`, `POST`, `PUT`, `DELETE` | Manage conditional-field-to-conditional-tuple associations |
| `/object_fields/{field_id}/until_conditionals` | `GET`, `POST`, `PUT`, `DELETE` | Manage object-field-to-until-conditional associations |
| `/switches/{switch_id}/switch_options` | `GET`, `POST`, `PUT`, `DELETE` | Manage switch-to-switch-option associations |
| `/switch_options/{option_id}/switch_action` | `GET`, `PUT`, `DELETE` | Retrieve, associate, or disassociate the option’s switch action |

## Dependency Association Routes

| Route | Methods | Purpose |
| --- | --- | --- |
| `/objects/{object_id}/dependencies` | `GET`, `PUT`, `DELETE` | List, associate, or disassociate object dependencies |
| `/switches/{switch_id}/dependencies` | `GET`, `PUT`, `DELETE` | List, associate, or disassociate switch dependencies |

## Configuration-Scoped Child Routes

| Route | Methods | Purpose |
| --- | --- | --- |
| `/configurations/{configuration_id}/port_tuples` | `GET`, `POST`, `PUT`, `DELETE` | Manage configuration port tuples |
| `/configurations/{configuration_id}/scopes` | `GET`, `POST`, `PUT`, `DELETE` | Manage configuration scopes |
| `/configurations/{configuration_id}/user_types` | `GET`, `POST`, `PUT`, `DELETE` | Manage configuration user types |
| `/configurations/{configuration_id}/copyright_entries` | `GET`, `POST`, `PUT`, `DELETE` | Manage configuration copyright entries |

## Required-Field Highlights

These changed and deserve special attention:

| Endpoint(s) | Required fields |
| --- | --- |
| `POST /parsers`, `PUT /parsers/{parser_id}` | `parser_name` |
| `POST /configurations`, `PUT /configurations/{configuration_id}` | `entry_point`, `uses_tcp`, `uses_layer_2`, `uses_udp`, `version` |
| `PUT /parsers/{parser_id}/configuration` | `configuration_id` |
| `POST /enums`, `PUT /enums/{enum_id}`, `POST /parsers/{parser_id}/enums` | `enum_name`, `enum_reference`, `enum_notes`, `enum_size`, `enum_endianness` |
| `POST /enum_values`, `PUT /enum_values/{value_id}`, `POST /enums/{enum_id}/enum_values` | `enum_value_name`, `enum_value`, `enum_log_value`, `enum_value_note` |
| `POST /bitfields`, `PUT /bitfields/{bitfield_id}`, `POST /parsers/{parser_id}/bitfields` | `bitfield_name`, `bitfield_size`, `bitfield_endianness`, `bitfield_reference`, `bitfield_note` |
| `POST /bitfield_fields`, `PUT /bitfield_fields/{field_id}`, `POST /bitfields/{bitfield_id}/bitfield_fields` | all bitfield-field properties |
| `POST /objects`, `POST /parsers/{parser_id}/objects` | `object_name`, `object_reference`, `object_note`, `log_independently`, `log_with_parent` |
| `POST /conditional_fields`, `POST /object_fields/{field_id}/conditional_fields` | `conditional_and`, `conditional_or`, `conditional_tuple_ids` |
| `PUT /conditional_fields/{conditional_id}` | `conditional_and`, `conditional_or` |
| `POST /until_conditionals`, `POST /object_fields/{field_id}/until_conditionals` | `condition_type`, `indicator` |
| `PUT /until_conditionals/{until_id}` | `condition_type`, `indicator` |
| `POST /user_types`, `PUT /user_types/{user_type_id}`, `POST /configurations/{configuration_id}/user_types` | `type_name`, `function_name`, `return_type` |
| `PUT /switch_options/{option_id}` | `switch_option_value`, `action_id` |

## Root Create Routes That Must Not Carry Parent IDs

These are intentional and enforced:

- `POST /enum_values` must not include `enum_id`
- `POST /inputs` must not include `object_field_id`
- `POST /conditional_fields` must not include `object_field_id`
- `POST /conditional_tuples` must not include `conditional_field_id`
- `POST /until_conditionals` must not include `object_field_id`
- `POST /port_tuples` must not include `configuration_id`
- `POST /scopes` must not include `configuration_id`
- `POST /user_types` must not include `configuration_id`
- `POST /copyright_entries` must not include `configuration_id`
- `POST /dependencies` must not include `object_id` or `switch_id`

## Verification Commands

```bash
PYTHONPATH=api .venv/bin/python scripts/generate_openapi.py --output docs/openapi.json
./scripts/run-scalar-prefill-validation.sh
source .venv/bin/activate && PYTHONPATH=api .venv/bin/python scripts/audit_openapi_consistency.py
```
