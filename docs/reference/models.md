# Data Model Reference

Canonical request/response shapes now live in Scalar via `docs/openapi.json`. This page summarizes the domain model and, most importantly, who owns which associations.

## Core Records

- `Parser`
  - Fields: `parser_id`, `parser_name`, optional `configuration_id`, `enum_ids`, `bitfield_ids`, `object_ids`, `switch_ids`
  - Path identity: `/parsers/{parser_id}`
- `Configuration`
  - Fields: `configuration_id`, parser metadata/protocol fields, `user_type_ids`, `port_tuple_ids`, optional `copyright_id`
  - Path identity: `/configurations/{configuration_id}`

## Parser-Owned Associations

- `Enum`
  - Fields: `enum_id`, `scope_id`, `enum_name`, `enum_reference`, `enum_notes`, `enum_size`, `enum_endianness`, `enum_value_ids`
  - Enum values use integer `enum_value` numbers and are stored exactly in `enum_values.field_value` as an integral `numeric(20,0)` column so unsigned 64-bit enum values fit. Within one enum, those numbers must be unique and must fit in the unsigned range for `enum_size`.
- `Bitfield`
  - Fields: `bitfield_id`, `scope_id`, `bitfield_name`, `bitfield_reference`, `bitfield_note`, `bitfield_size`, `bitfield_endianness`, `bitfield_field_ids`
  - Bitfield fields use zero-based inclusive bit indexes. Fields must stay within `bitfield_size` and must not overlap other fields in the same bitfield.
- `Object`
  - Fields: `object_id`, `scope_id`, `object_name`, `object_reference`, `object_note`, `log_independently`, `log_with_parent`, `object_field_ids`
- `Switch`
  - Fields: `switch_id`, `scope_id`, `switch_name`, `switch_option_ids`

These resources can be created globally first, then associated to a parser through:

- `/parsers/{parser_id}/enums`
- `/parsers/{parser_id}/bitfields`
- `/parsers/{parser_id}/objects`
- `/parsers/{parser_id}/switches`

## Configuration-Owned Associations

- `PortTuple`
  - Fields: `port_tuple_id`, `tcp_or_udp`, `number`, optional `configuration_id` in responses
- `Scope`
  - Fields: `scope_id`, `name`, optional `configuration_id` in responses
- `UserType`
  - Fields: `user_type_id`, `type_name`, `function_name`, `return_type`, optional `configuration_id` in responses
- `Copyright`
  - Fields: `copyright_id`, `copyright_holder_name`, `copyright_contact_email`, `license`, optional `configuration_id` in responses

These records no longer accept `configuration_id` on root create routes. Configuration ownership is managed through:

- `/configurations/{configuration_id}/port_tuples`
- `/configurations/{configuration_id}/scopes`
- `/configurations/{configuration_id}/user_types`
- `/configurations/{configuration_id}/copyright_entries`

## Object-Field-Owned Associations

- `ObjectField`
  - Fields: `object_field_id`, `object_field_*`, `input_ids`, `conditional_field_ids`, `until_conditional_ids`
- `Input`
  - Fields: `input_id`, `source`, `is_additional`
- `ConditionalField`
  - Fields: `conditional_field_id`, `conditional_and`, `conditional_or`, `conditional_tuple_ids`
- `ConditionalTuple`
  - Fields: `conditional_tuple_id`, `indicator`, `operator`, `value`
- `UntilConditional`
  - Fields: `until_conditional_id`, `condition_type`, `indicator`, optional `minus`

Important ownership rules:

- `POST /inputs` does not take `object_field_id`
- `POST /conditional_fields` does not take `object_field_id`
- `POST /conditional_tuples` does not take `conditional_field_id`
- `POST /until_conditionals` does not take `object_field_id`

Parent/child association is handled from the parent side:

- `/object_fields/{field_id}/inputs`
- `/object_fields/{field_id}/conditional_fields`
- `/conditional_fields/{conditional_id}/conditional_tuples`
- `/object_fields/{field_id}/until_conditionals`

## Dependency Model

- `Dependency`
  - Fields: `dependency_id`, `name`, `type`, `size`, `reference_type`, `scope`, `description`, `notes`, `endianness`, `object_ids`, `switch_ids`

Dependencies no longer track `object_id` or `switch_id` directly on the dependency record. Those links are now maintained through association tables and exposed through:

- `/objects/{object_id}/dependencies`
- `/switches/{switch_id}/dependencies`

## Removed Parent-Tracking Fields

These fields were intentionally removed from root create/update shapes:

- `configuration_id` from root `port_tuples`, `scopes`, `user_types`, `copyright_entries`
- `enum_id` from root `enum_values`
- `object_field_id` from root `inputs`, `conditional_fields`, `until_conditionals`
- `conditional_field_id` from root `conditional_tuples`
- `dependency_ids` from `objects`, parser-scoped object creation, and `object_fields`
- `object_id` / `switch_id` from root `dependencies`
