# Request / Response Forms

Scalar remains the canonical payload reference. This page keeps copy-ready examples for the routes whose contract changed during the parser/configuration alignment work.

## Parsers

### `POST /parsers`

```json
{
  "parser_name": "DemoParser",
  "enum_ids": [],
  "bitfield_ids": [],
  "object_ids": [],
  "switch_ids": []
}
```

Response:

```json
{
  "parser_id": 12
}
```

### `PUT /parsers/{parser_id}`

Required: `parser_name`. Include it even when you are only updating associations or `configuration_id`.

```json
{
  "parser_name": "DemoParserRenamed",
  "configuration_id": 4,
  "enum_ids": [1, 2],
  "bitfield_ids": [3],
  "object_ids": [5],
  "switch_ids": [6]
}
```

## Configurations

### `GET /configurations`

Response:

```json
{
  "num_of_configurations": 2,
  "configurations": [
    {
      "configuration_id": 4,
      "entry_point": "parse",
      "uses_tcp": true,
      "uses_layer_2": false,
      "uses_udp": false,
      "version": "1.0.0",
      "short_description": "TCP parser",
      "long_description": "Configuration for the TCP parser.",
      "conversion_file": "conversion.py",
      "signature_file": "signature.py",
      "gitignore": "*.tmp",
      "user_type_ids": [8],
      "port_tuple_ids": [9],
      "copyright_id": 10
    }
  ]
}
```

### `POST /configurations`

```json
{
  "entry_point": "parse",
  "uses_tcp": true,
  "uses_layer_2": false,
  "uses_udp": false,
  "version": "1.0.0",
  "short_description": "TCP parser",
  "long_description": "Configuration for the TCP parser.",
  "conversion_file": "conversion.py",
  "signature_file": "signature.py",
  "gitignore": "*.tmp",
  "user_type_ids": [8],
  "port_tuple_ids": [9],
  "copyright_id": 10
}
```

Response:

```json
{
  "configuration_id": 4
}
```

### `PUT /configurations/{configuration_id}`

```json
{
  "entry_point": "parse_updated",
  "uses_tcp": true,
  "uses_layer_2": false,
  "uses_udp": false,
  "version": "1.0.1",
  "short_description": "Updated parser",
  "long_description": "Updated configuration details.",
  "conversion_file": "conversion_updated.py",
  "signature_file": "signature_updated.py",
  "gitignore": "*.cache",
  "user_type_ids": [8],
  "port_tuple_ids": [9],
  "copyright_id": 10
}
```

### `POST /parsers/{parser_id}/configuration`

Creates a new configuration and associates it with the parser.

```json
{
  "entry_point": "parse",
  "uses_tcp": true,
  "uses_layer_2": false,
  "uses_udp": false,
  "version": "1.0.0",
  "short_description": "TCP parser",
  "long_description": "Configuration for the TCP parser."
}
```

### `PUT /parsers/{parser_id}/configuration`

Associates an existing configuration with the parser.

```json
{
  "configuration_id": 4
}
```

## Configuration-Owned Resources

### `POST /port_tuples`

```json
{
  "tcp_or_udp": "tcp",
  "number": 443
}
```

### `POST /configurations/{configuration_id}/port_tuples`

```json
{
  "tcp_or_udp": "tcp",
  "number": 443
}
```

### `POST /user_types`

```json
{
  "type_name": "tcp_flags_t",
  "function_name": "to_tcp_flags",
  "return_type": "uint"
}
```

### `POST /configurations/{configuration_id}/user_types`

```json
{
  "type_name": "tcp_flags_t",
  "function_name": "to_tcp_flags",
  "return_type": "uint"
}
```

### `DELETE /copyright_entries/{copyright_id}`

Response:

```json
{
  "impacted_parser_names": ["DemoParser"],
  "impacted_configurations": [4]
}
```

## Enums

### `POST /enums`

```json
{
  "enum_name": "status_enum",
  "enum_reference": "RFC-TEST",
  "enum_notes": "Status values.",
  "enum_size": 8,
  "enum_endianness": "big",
  "scope_id": 1
}
```

### `PUT /enums/{enum_id}`

```json
{
  "enum_name": "status_enum",
  "enum_reference": "RFC-UPDATED",
  "enum_notes": "Updated status values.",
  "enum_size": 8,
  "enum_endianness": "little",
  "scope_id": 1
}
```

### `POST /enum_values`

```json
{
  "enum_value_name": "STATUS_OK",
  "enum_value": 1,
  "enum_log_value": "ok",
  "enum_value_note": "Used when parsing succeeds."
}
```

Do not send `enum_id` on this route. Associate the value through `/enums/{enum_id}/enum_values`.

`enum_value` is an unsigned integer. Standalone values must be `0` through `18446744073709551615`. Once associated with an enum, the value must fit in that enum's bit width and must be unique within that enum.

## Bitfields

### `POST /bitfields`

```json
{
  "bitfield_name": "tcp_flags",
  "bitfield_reference": "RFC-TEST",
  "bitfield_note": "TCP flags bitfield.",
  "bitfield_size": 16,
  "bitfield_endianness": "big",
  "scope_id": 1
}
```

### `POST /bitfield_fields`

```json
{
  "bitfield_field_name": "ACK",
  "bitfield_field_description": "Acknowledgement flag.",
  "bitfield_field_note": "Set when ACK is present.",
  "bitfield_field_type": "uint",
  "bitfield_field_reference_type": "uint",
  "bitfield_field_starting_bit": 4,
  "bitfield_field_ending_bit": 4
}
```

## Objects And Object Fields

### `POST /objects`

```json
{
  "object_name": "tcp_header",
  "object_reference": "RFC-TEST",
  "object_note": "TCP header object.",
  "log_independently": false,
  "log_with_parent": true,
  "scope_id": 1
}
```

Do not send `dependency_ids` on object creation.

### `POST /object_fields`

```json
{
  "object_field_offset": 0,
  "object_field_name": "source_port",
  "object_field_description": "TCP source port.",
  "object_field_type": "uint",
  "object_field_size": 16,
  "object_field_notes": "Network-order field.",
  "object_field_reference_type": "uint",
  "object_field_reference_scope": "global",
  "object_field_endianness": "big"
}
```

Use `object_field_element_type` only when `object_field_type` is `list`.

Do not send `dependency_ids` on object-field creation.

## Object-Field Children

### `POST /inputs`

```json
{
  "source": "packet.length",
  "is_additional": false
}
```

Do not send `object_field_id` on the root route.

### `POST /until_conditionals`

```json
{
  "condition_type": "size",
  "indicator": "length",
  "minus": 1
}
```

`minus` is optional. Do not send `object_field_id` on the root route.

### `PUT /until_conditionals/{until_id}`

```json
{
  "condition_type": "size",
  "indicator": "payload_length",
  "minus": 0
}
```

### `POST /conditional_fields`

```json
{
  "conditional_and": true,
  "conditional_or": false,
  "conditional_tuple_ids": [11, 12]
}
```

Do not send `object_field_id` on the root route.

### `POST /conditional_tuples`

```json
{
  "indicator": "flag",
  "operator": "==",
  "value": 1
}
```

Do not send `conditional_field_id` on the root route.

## Switches

### `PUT /switch_options/{option_id}`

```json
{
  "switch_option_value": "2",
  "action_id": 7
}
```

## Dependencies

### `POST /dependencies`

```json
{
  "name": "payload_size",
  "type": "uint",
  "size": 16,
  "reference_type": "uint",
  "scope": "global",
  "description": "Payload size dependency.",
  "notes": "Resolved before object parsing.",
  "endianness": "big"
}
```

Do not send `object_id`, `switch_id`, or `dependency_ids` here. Attach dependencies only through:

- `PUT /objects/{object_id}/dependencies`
- `PUT /switches/{switch_id}/dependencies`
