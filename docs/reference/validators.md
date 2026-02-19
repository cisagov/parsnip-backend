# Validation Rules

This section summarizes the rules enforced in `api/validators.py` for docx endpoints.

## Configuration
Required fields: `parser_name`, `entry_point`, `uses_tcp_ip`, `uses_layer_2`, `uses_udp`.

Rules:
- `parser_name` and `entry_point` must be strings.
- `uses_tcp_ip`, `uses_layer_2`, and `uses_udp` must be booleans.
- `uses_tcp_ip` and `uses_layer_2` cannot both be true.
- `ethernet_protocol_number` is required when `uses_layer_2` is true.
- `port_tuples` must be unique when provided.

## Enum
Required fields: `name`, `size`.

Rules:
- `name` must be a string.
- `size` must be one of `8`, `16`, `32`, or `64`.
- `reference` and `note` are optional strings.
- `endianness` is optional and must be `big` or `little` when provided.

## EnumValue
Required fields: `field_name`, `field_value`, `log_value`.

Rules:
- All required fields must be strings.
- `field_note` is optional and must be a string when provided.

## Bitfield
Required fields: `bitfield_name`, `bitfield_size`.

Rules:
- `bitfield_name` must be a string.
- `bitfield_size` must be one of `8`, `16`, `32`, or `64`.
- `endianness` is optional and must be `big` or `little` when provided.

## BitfieldField
Required fields: `field_name`, `field_type`, plus one of `bit_range` or `starting_bit`.

Rules:
- `field_type` must be in `VALID_FIELD_TYPES`.
- `bit_range` must be a string in `x` or `x..y` form when provided.
- `starting_bit` must be an integer and cannot exceed `ending_bit` when provided.
- `reference_type` is required when `field_type` is `enum`.
- `endianness` must be `big` or `little` when provided.

## ObjectField
Required fields for create: `offset`, `name`, `type`.

Rules:
- `offset` must be an integer.
- `name` must be a string.
- `type` must be in `VALID_FIELD_TYPES`.
- `reference_type` is required when `type` is `enum`, `object`, `bitfield`, or `switch`.
- `endianness` must be `big` or `little` when provided.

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
Required fields for create: `name`, `switch_options`.

Rules:
- `name` must be a string.
- `switch_options` must be a list of integers when provided.

## SwitchOption
Required fields for create: `value`, `action`.

Rules:
- `value` must be a string.
- `action` must be an integer (switch action id).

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
Required fields: `protocol`, `port`.

Rules:
- `protocol` must be a string.
- `port` must be an integer.
