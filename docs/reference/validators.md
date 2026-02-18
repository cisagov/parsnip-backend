# Validation Rules

This section summarizes the rules enforced in `api/validators.py`.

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
- `bit_range` must be a valid integer or `x..y` range string.
- `starting_bit` must be an integer and cannot exceed `ending_bit`.
- `reference_type` is required when `field_type` is `enum`.

## ObjectField
Required fields for create: `offset`, `name`, `type`.

Rules:
- `offset` must be an integer.
- `name` must be a string.
- `type` must be in `VALID_FIELD_TYPES`.
- `reference_type` is required when `type` is `enum`, `object`, `bitfield`, or `switch`.

## Dependency
Required fields: `name`, `type`.

Rules:
- `name` and `type` must be strings.
- `size` must be an integer when provided.
- `reference_type` and `reference_scope` must be strings when provided.
- For complex types, `reference_type` and `reference_scope` are required.

## UserType
Required fields: `type_name`.

Rules:
- `type_name` must be a string.
- `func_name` and `return_type` must be strings when provided.

## PortTuple
Required fields: `protocol`, `port`.

Rules:
- `protocol` must be a string.
- `port` must be an integer.

## SwitchDependency
Required fields: `name`, `type`.

Rules:
- `type` must be in `VALID_FIELD_TYPES` or `COMPLEX_TYPES`.
- For `uint` and `int`, `size` must be in `VALID_UINT_SIZES` when provided.
