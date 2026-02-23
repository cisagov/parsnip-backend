# Validation Rules

This section summarizes the rules enforced in `api/validators.py` for docx endpoints. When the API accepts aliases, the docx name is listed first.

## Configuration
Required fields: `parser_name` (injected by parser routes), `entry_point`, `uses_tcp`, `uses_layer_2`, `uses_udp`.

Aliases:
- `uses_tcp` -> `uses_tcp_ip` (internal storage)
- `port_tuple` -> `port_tuples`

Rules:
- `parser_name` and `entry_point` must be strings.
- `uses_tcp`, `uses_layer_2`, and `uses_udp` must be booleans.
- `uses_tcp` and `uses_layer_2` cannot both be true.
- `ethernet_protocol_number` is required when `uses_layer_2` is true.
- `port_tuples` must be unique when provided.

## Enum
Required fields: `enum_name`, `enum_size`.

Rules:
- `enum_name` must be a string.
- `enum_size` must be one of `8`, `16`, `32`, or `64`.
- `enum_reference` is an optional string.
- `enun_notes` is an optional string (docx spelling).
- `enum_endianness` is optional and must be `big` or `little` when provided.

## EnumValue
Required fields: `enum_field_name`, `enum_field_value`, `enum_log_value`.

Rules:
- All required fields must be strings.
- `enum_field_note` is optional and must be a string when provided.

## Bitfield
Required fields: `bitfield_name`, `bitfield_size`.

Rules:
- `bitfield_name` must be a string.
- `bitfield_size` must be one of `8`, `16`, `32`, or `64`.
- `bitfield_endianness` is optional and must be `big` or `little` when provided.

## BitfieldField
Required fields: `bitfield_field_name`, `bitfield_field_type`, `bitfield_field_starting_bit`.

Rules:
- `bitfield_field_type` must be in `VALID_FIELD_TYPES`.
- `bitfield_field_starting_bit` must be an integer.
- `bitfield_field_ending_bit` is optional; when provided it must be an integer and not less than `bitfield_field_starting_bit`.
- `bitfield_field_reference_type` is required when `bitfield_field_type` is `enum`.
- `endianness` must be `big` or `little` when provided.

## ObjectField
Required fields for create: `object_offset`, `object_name`, `object_type`.

Notes:
- The API normalizes both `object_*` (docx request/detail shape) and `object_field_*` (list shape) field names.

Rules:
- `object_offset` must be an integer.
- `object_name` must be a string.
- `object_type` must be in `VALID_FIELD_TYPES`.
- `object_reference_type` is required when `object_type` is `enum`, `object`, `bitfield`, or `switch`.
- `object_endianness` must be `big` or `little` when provided.

## UntilConditional
Required fields for create: `condition_type`, `indicator`, `minus`.

Rules:
- `condition_type` and `indicator` must be strings.
- `minus` must be an integer.

## ConditionalField
Required fields for create: `conditional_and`, `conditional_or`.

Rules:
- `conditional_and` and `conditional_or` must be booleans.
- `conditional_tuples` must be a list when provided.

## ConditionalTuple
Required fields for create: `indicator`, `operator`, `value`.

Rules:
- `indicator` and `operator` must be strings.
- `value` must be an integer.

## Switch
Required fields for create: `name`.

Rules:
- `name` must be a string.
- `switch_options` must be a list of integers when provided.

## SwitchOption
Required fields for create: `value`, `action`.

Rules:
- `value` must be a string.
- `action` must be an integer (switch action id).
- Updates accept `value` only; use `/switch_options/<id>/switch_action` to change the action.

## SwitchAction
Required fields for create: `action_name`, `action_type`, `reference_type`, `scope`.

Rules:
- All action fields must be strings when provided.

## Dependency
Required fields for create: `name`, `type`.

Rules:
- `name` and `type` must be strings.
- `size` must be an integer when provided; for `uint`/`int` types, `size` must be in `VALID_UINT_SIZES`.
- `reference_type` and `scope` must be strings when provided.
- For complex types (`enum`, `object`, `bitfield`, `switch`), `reference_type` and `scope` are required.
- `endianness` must be `big` or `little` when provided.

## UserType
Required fields: `type_name`.

Rules:
- `type_name` must be a string.
- `function_name` and `return_type` must be strings when provided.

## PortTuple
Required fields: `number`, `tcp_or_udp`.

Rules:
- `tcp_or_udp` must be a string.
- `number` must be an integer.
