# Validation Rules

Canonical source of truth for payload field names and endpoint contracts: [Official API Reference](api-reference.md).

Validation logic lives in `api/validators.py`.

## Key Required Field Rules

- Configuration create (`POST /parsers/<parser_name>/configuration`):
  - Required: `entry_point`, `uses_tcp`, `uses_layer_2`, `uses_udp`
  - Conditional required: `ethernet_protocol_number` when `uses_layer_2=true`

- Enum create:
  - Required: `enum_name`, `enum_size`
  - Optional: `scope_id` (integer; defaults to `general` when omitted)

- Enum value create:
  - Required: `enum_value_name`, `enum_value`, `enum_log_value`

- Bitfield create/update:
  - Required: `bitfield_name`, `bitfield_size`
  - Optional: `scope_id` (integer; defaults to `general` when omitted)

- Bitfield field create/update:
  - Required: `bitfield_field_name`, `bitfield_field_type`, `bitfield_field_starting_bit`
  - Conditional required: `bitfield_field_reference_type` when type is `enum`
  - Rejected: `bitfield_id`, `field_scope`

- Object create/update:
  - Required on create: `object_name`
  - Optional: `scope_id` (integer; defaults to `general` when omitted)

- Object field create:
  - Required: `object_field_offset`, `object_field_name`, `object_field_type`
  - Conditional required: `object_field_reference_type` when type is one of `enum`, `object`, `bitfield`, `switch`

- Until conditional create:
  - Required: `condition_type`, `indicator`, `minus`

- Conditional field create:
  - Required: `conditional_and`, `conditional_or`

- Conditional tuple create:
  - Required: `indicator`, `operator`, `value`

- Switch create:
  - Required: `switch_name`, `switch_option_ids`
  - Optional: `scope_id` (integer; defaults to `general` when omitted)

- Switch option create:
  - Required: `switch_option_value`, `action_id`

- Switch action create:
  - Required: `switch_action_name`, `switch_action_type`, `switch_action_reference_type`, `switch_action_scope`

- Dependency create:
  - Required: `name`, `type`
  - Conditional required for complex types (`enum`, `object`, `bitfield`, `switch`): `reference_type`, `scope`

- User type create/update:
  - Required: `type_name`

- Port tuple create/update:
  - Required: `tcp_or_udp`, `number`

## Type/Constraint Highlights

- `enum_size` and `bitfield_size` must be one of: `8`, `16`, `32`, `64`.
- Endianness fields must be `big` or `little` when provided.
- `scope_id` must be an integer when provided on enum, bitfield, object, or switch payloads.
- `bitfield_fields` payloads must not include `bitfield_id` or `field_scope`; ownership is managed from the parent bitfield.
- Association ID lists (for example `*_ids`) must be arrays of integers.
- ID arrays with uniqueness constraints (for example `port_tuple_ids`) must not contain duplicates.

## Scope Defaulting

- Objects, enums, bitfields, and switches persist a `scope_id` in responses.
- If their create/update payloads omit `scope_id` (or pass `null` where supported), the server resolves a default `general` scope.
- When a parser configuration exists, the default `general` scope is created under that configuration; otherwise a global `general` scope is used.

## Test Coverage

Required/optional behavior is explicitly tested in:
- `test/validation/test_required_optional_fields.py`
