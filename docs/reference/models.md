# Data Model (API Shape)

Canonical source of truth for request/response payloads: [Official API Reference](api-reference.md).

This page summarizes the canonical API resource objects (response shapes).

Enums, bitfields, objects, and switches now include `scope_id`. When create/update requests omit `scope_id`, the API resolves or creates a default `general` scope for that resource context.

## Core Resources
- `Parser`: `parser_id`, `parser_name`, `configuration_id`, `object_ids`, `enum_ids`, `switch_ids`, `bitfield_ids`
- `Configuration`: `configuration_id`, protocol flags/metadata, `user_type_ids`, `port_tuple_ids`, optional `copyright_id`
- `PortTuple`: `port_tuple_id`, `tcp_or_udp`, `number`
- `Scope`: `scope_id`, `name`
- `UserType`: `user_type_id`, `type_name`, optional `function_name`, `return_type`
- `CopyrightEntry`: `copyright_id`, holder/email/license fields

## Enum Resources
- `Enum`: `enum_id`, `scope_id`, `enum_name`, `enum_reference`, `enum_notes`, `enum_size`, `enum_endianness`, `enum_value_ids`
- `EnumValue`: `enum_value_id`, `enum_value_name`, `enum_value`, `enum_log_value`, `enum_value_note`
  Enum-value ownership lives on `Enum.enum_value_ids`; enum values do not expose or accept a parent id field.

## Bitfield Resources
- `Bitfield`: `bitfield_id`, `scope_id`, `bitfield_name`, `bitfield_reference`, `bitfield_note`, `bitfield_size`, `bitfield_endianness`, `bitfield_field_ids`
- `BitfieldField`: `bitfield_field_id`, `bitfield_field_name`, `bitfield_field_description`, `bitfield_field_note`, `bitfield_field_type`, `bitfield_field_reference_type`, `bitfield_field_starting_bit`, `bitfield_field_ending_bit`
  Bitfield-field ownership lives on `Bitfield.bitfield_field_ids`; bitfield fields do not expose parent or scope fields of their own.

## Object Resources
- `Object`: `object_id`, `scope_id`, `object_name`, `object_reference`, `object_note`, `log_independently`, `log_with_parent`, `object_field_ids`
- `ObjectField` (list): `object_field_id`, `object_field_*`, `input_ids`, `conditional_field_ids`, `until_conditional_ids`
- `ObjectFieldDetail` (single): `ObjectField` fields plus `dependency_ids`
- `Input`: `input_id`, `source`, `is_additional`
- `UntilConditional`: `until_conditional_id`, `condition_type`, `indicator`, `minus`
- `ConditionalField`: `conditional_field_id`, `conditional_and`, `conditional_or`, `conditional_tuple_ids`
- `ConditionalTuple`: `conditional_tuple_id`, `indicator`, `operator`, `value`

## Switch Resources
- `Switch`: `switch_id`, `scope_id`, `switch_name`, `switch_option_ids`
- `SwitchOption`: `switch_option_id`, `switch_option_value`, `action_id`
- `SwitchAction`: `switch_action_id`, `switch_action_name`, `switch_action_type`, `switch_action_reference_type`, `switch_action_scope`

## Dependency Resource
- `Dependency`: `dependency_id`, `name`, `type`, optional `size`, `reference_type`, `scope`, `description`, `notes`, `endianness`
