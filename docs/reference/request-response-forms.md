# Request/Response Forms

This page gives copy-friendly JSON forms for the current API implementation.

Canonical method/path list is still in [Official API Reference](api-reference.md).

## Usage Notes

- `*_id` fields are single IDs.
- `*_ids` fields are arrays of IDs.
- `num_*` fields are list counts.
- Fields shown in `Optional` blocks are optional unless explicitly required by endpoint validation.
- If `scope_id` is omitted for enums, bitfields, objects, or switches, the API resolves a default `general` scope automatically.

## Parsers

### `POST /parsers`

Required:
- `parser_name`

```json
{
  "parser_name": "MyParser"
}
```

Optional:

```json
{
  "parser_name": "MyParser",
  "configuration_id": 1,
  "object_ids": [1, 2],
  "enum_ids": [1, 2],
  "switch_ids": [1],
  "bitfield_ids": [1]
}
```

Response:

```json
{
  "parser_id": 1
}
```

### `GET /parsers`

```json
{
  "num_parsers": 1,
  "parsers": [
    {
      "parser_id": 1,
      "parser_name": "MyParser",
      "configuration_id": 1,
      "object_ids": [1],
      "enum_ids": [1],
      "switch_ids": [1],
      "bitfield_ids": [1]
    }
  ]
}
```

### `GET /parsers/<parser_name>`

```json
{
  "parser_id": 1,
  "parser_name": "MyParser",
  "configuration_id": 1,
  "object_ids": [1],
  "enum_ids": [1],
  "switch_ids": [1],
  "bitfield_ids": [1]
}
```

## Parser Configuration

### `POST /parsers/<parser_name>/configuration`

Required:
- `entry_point`
- `uses_tcp`
- `uses_layer_2`
- `uses_udp`

Conditionally required:
- `ethernet_protocol_number` when `uses_layer_2=true`

```json
{
  "entry_point": "parse",
  "uses_tcp": true,
  "uses_layer_2": false,
  "uses_udp": false
}
```

Optional:

```json
{
  "entry_point": "parse",
  "uses_tcp": true,
  "uses_layer_2": false,
  "uses_udp": false,
  "ethernet_protocol_number": 2048,
  "version": "1.0.0",
  "short_description": "Short",
  "long_description": "Long",
  "conversion_file": "convert.py",
  "signature_file": "sig.json",
  "gitignore": "*.tmp",
  "copyright_id": 1,
  "user_type_ids": [1],
  "port_tuple_ids": [1]
}
```

Response (`POST`/`PUT`):

```json
{
  "configuration_id": 1
}
```

Creating a parser configuration also ensures a `general` scope exists under `/configurations/<configuration_id>/scopes`.

Response (`GET /parsers/<parser_name>/configuration`):

```json
{
  "configuration_id": 1,
  "entry_point": "parse",
  "uses_tcp": true,
  "uses_udp": false,
  "uses_layer_2": false,
  "ethernet_protocol_number": 2048,
  "version": "1.0.0",
  "short_description": "Short",
  "long_description": "Long",
  "conversion_file": "convert.py",
  "signature_file": "sig.json",
  "gitignore": "*.tmp",
  "copyright_id": 1,
  "user_type_ids": [1],
  "port_tuple_ids": [1]
}
```

## Enums and Enum Values

### `POST /enums`

Required:
- `enum_name`
- `enum_size`

```json
{
  "enum_name": "Status",
  "enum_size": 8
}
```

Optional:

```json
{
  "enum_name": "Status",
  "enum_size": 8,
  "scope_id": 1,
  "enum_reference": "RFC-123",
  "enum_notes": "Meaning of values",
  "enum_endianness": "little",
  "enum_value_ids": [1, 2]
}
```

Enum object response:

```json
{
  "enum_id": 1,
  "scope_id": 1,
  "enum_name": "Status",
  "enum_reference": "RFC-123",
  "enum_notes": "Meaning of values",
  "enum_size": 8,
  "enum_endianness": "little",
  "enum_value_ids": [1, 2]
}
```

### `POST /enum_values` or `POST /enums/<enum_id>/enum_values`

Required:
- `enum_value_name`
- `enum_value`
- `enum_log_value`

```json
{
  "enum_value_name": "OK",
  "enum_value": "1",
  "enum_log_value": "OK"
}
```

Optional:

```json
{
  "enum_value_name": "OK",
  "enum_value": "1",
  "enum_log_value": "OK",
  "enum_value_note": "Everything good"
}
```

Enum-value ownership is controlled from the parent enum via `enum_value_ids` or `/enums/<enum_id>/enum_values`. `enum_id` is not accepted on enum-value payloads.

Enum value object response:

```json
{
  "enum_value_id": 1,
  "enum_value_name": "OK",
  "enum_value": "1",
  "enum_log_value": "OK",
  "enum_value_note": "Everything good"
}
```

## Bitfields and Bitfield Fields

### `POST /bitfields`

Required:
- `bitfield_name`
- `bitfield_size`

```json
{
  "bitfield_name": "Flags",
  "bitfield_size": 32
}
```

Optional:

```json
{
  "bitfield_name": "Flags",
  "bitfield_size": 32,
  "scope_id": 1,
  "bitfield_reference": "Spec",
  "bitfield_note": "Header flags",
  "bitfield_endianness": "little",
  "bitfield_field_ids": [1, 2]
}
```

Bitfield object response:

```json
{
  "bitfield_id": 1,
  "scope_id": 1,
  "bitfield_name": "Flags",
  "bitfield_reference": "Spec",
  "bitfield_note": "Header flags",
  "bitfield_size": 32,
  "bitfield_endianness": "little",
  "bitfield_field_ids": [1, 2]
}
```

### `POST /bitfield_fields` or `POST /bitfields/<bitfield_id>/bitfield_fields`

Required:
- `bitfield_field_name`
- `bitfield_field_type`
- `bitfield_field_starting_bit`

```json
{
  "bitfield_field_name": "ACK",
  "bitfield_field_type": "uint",
  "bitfield_field_starting_bit": 0
}
```

Optional:

```json
{
  "bitfield_field_name": "ACK",
  "bitfield_field_type": "uint",
  "bitfield_field_starting_bit": 0,
  "bitfield_field_ending_bit": 0,
  "bitfield_field_description": "Ack bit",
  "bitfield_field_note": "Bit note",
  "bitfield_field_reference_type": "Status"
}
```

`POST /bitfield_fields` creates a standalone field. To attach it, use `PUT /bitfields/<bitfield_id>/bitfield_fields` or include the field ID in a bitfield's `bitfield_field_ids`. `bitfield_fields` payloads do not accept `bitfield_id` or `field_scope`.

Bitfield field object response:

```json
{
  "bitfield_field_id": 1,
  "bitfield_field_name": "ACK",
  "bitfield_field_description": "Ack bit",
  "bitfield_field_note": "Bit note",
  "bitfield_field_type": "uint",
  "bitfield_field_reference_type": "Status",
  "bitfield_field_starting_bit": 0,
  "bitfield_field_ending_bit": 0
}
```

## Objects and Object Fields

### `POST /objects`

Required:
- `object_name`

```json
{
  "object_name": "Header"
}
```

Optional:

```json
{
  "object_name": "Header",
  "scope_id": 1,
  "object_reference": "Spec",
  "object_note": "Top-level object",
  "log_independently": true,
  "log_with_parent": false,
  "object_field_ids": [1, 2],
  "dependency_ids": [1]
}
```

Object response:

```json
{
  "object_id": 1,
  "scope_id": 1,
  "object_name": "Header",
  "object_reference": "Spec",
  "object_note": "Top-level object",
  "log_independently": true,
  "log_with_parent": false,
  "object_field_ids": [1, 2]
}
```

### `POST /object_fields` or `POST /objects/<object_id>/object_fields`

Required:
- `object_field_offset`
- `object_field_name`
- `object_field_type`

```json
{
  "object_field_offset": 0,
  "object_field_name": "version",
  "object_field_type": "uint"
}
```

Optional:

```json
{
  "object_field_offset": 0,
  "object_field_name": "version",
  "object_field_type": "uint",
  "object_field_size": 8,
  "object_field_description": "Version field",
  "object_field_notes": "Notes",
  "object_field_reference_type": "Status",
  "object_field_element_type": "byte",
  "object_field_reference_scope": "general",
  "object_field_endianness": "little",
  "input_ids": [1],
  "conditional_field_ids": [1],
  "until_conditional_ids": [1],
  "dependency_ids": [1]
}
```

Object field detail response (`GET /object_fields/<field_id>`):

```json
{
  "object_field_id": 1,
  "object_field_offset": 0,
  "object_field_name": "version",
  "object_field_description": "Version field",
  "object_field_type": "uint",
  "object_field_size": 8,
  "object_field_notes": "Notes",
  "object_field_reference_type": "Status",
  "object_field_element_type": "byte",
  "object_field_reference_scope": "general",
  "object_field_endianness": "little",
  "input_ids": [1],
  "conditional_field_ids": [1],
  "until_conditional_ids": [1],
  "dependency_ids": [1]
}
```

## Inputs and Conditionals

### `POST /inputs` (or nested on `/object_fields/<field_id>/inputs`)

```json
{
  "source": "field_name",
  "is_additional": false,
  "object_field_id": 1
}
```

Response object:

```json
{
  "input_id": 1,
  "source": "field_name",
  "is_additional": false
}
```

### `POST /until_conditionals` (or nested)

```json
{
  "condition_type": "size",
  "indicator": "length",
  "minus": 1,
  "object_field_id": 1
}
```

Response object:

```json
{
  "until_conditional_id": 1,
  "condition_type": "size",
  "indicator": "length",
  "minus": 1
}
```

### `POST /conditional_fields` (or nested)

```json
{
  "conditional_and": true,
  "conditional_or": false,
  "conditional_tuple_ids": [1],
  "object_field_id": 1
}
```

Response object:

```json
{
  "conditional_field_id": 1,
  "conditional_and": true,
  "conditional_or": false,
  "conditional_tuple_ids": [1]
}
```

### `POST /conditional_tuples` (or nested)

```json
{
  "indicator": "flag",
  "operator": "==",
  "value": 1,
  "conditional_field_id": 1
}
```

Response object:

```json
{
  "conditional_tuple_id": 1,
  "indicator": "flag",
  "operator": "==",
  "value": 1
}
```

## Switches, Switch Options, Switch Actions

### `POST /switches`

Required:
- `switch_name`
- `switch_option_ids`

```json
{
  "switch_name": "DispatchByType",
  "scope_id": 1,
  "switch_option_ids": []
}
```

Switch object response:

```json
{
  "switch_id": 1,
  "scope_id": 1,
  "switch_name": "DispatchByType",
  "switch_option_ids": [1]
}
```

### `POST /switch_actions`

Required:
- `switch_action_name`
- `switch_action_type`
- `switch_action_reference_type`
- `switch_action_scope`

```json
{
  "switch_action_name": "ParseHeader",
  "switch_action_type": "object",
  "switch_action_reference_type": "Header",
  "switch_action_scope": "general"
}
```

Switch action response:

```json
{
  "switch_action_id": 1,
  "switch_action_name": "ParseHeader",
  "switch_action_type": "object",
  "switch_action_reference_type": "Header",
  "switch_action_scope": "general"
}
```

### `POST /switch_options` (or nested)

Required:
- `switch_option_value`
- `action_id`

```json
{
  "switch_option_value": "1",
  "action_id": 1
}
```

Switch option response:

```json
{
  "switch_option_id": 1,
  "switch_option_value": "1",
  "action_id": 1
}
```

## Dependencies

### `POST /dependencies`

Required:
- `name`
- `type`

```json
{
  "name": "context_field",
  "type": "uint"
}
```

Optional:

```json
{
  "name": "context_field",
  "type": "uint",
  "size": 8,
  "reference_type": "Status",
  "scope": "general",
  "description": "Used in object parsing",
  "notes": "Optional notes",
  "endianness": "little",
  "object_id": 1,
  "switch_id": 1
}
```

Dependency response:

```json
{
  "dependency_id": 1,
  "name": "context_field",
  "type": "uint",
  "size": 8,
  "reference_type": "Status",
  "scope": "general",
  "description": "Used in object parsing",
  "notes": "Optional notes",
  "endianness": "little"
}
```

## Common Association Request Forms

These request bodies are for dedicated association routes. For example, `{ "enum_id": 1 }` is valid for parser/enum association endpoints, not for enum-value create/update payloads.

```json
{
  "enum_id": 1
}
```

```json
{
  "enum_value_id": 1
}
```

```json
{
  "bitfield_id": 1
}
```

```json
{
  "bitfield_field_id": 1
}
```

```json
{
  "object_id": 1
}
```

```json
{
  "object_field_id": 1
}
```

```json
{
  "input_id": 1
}
```

```json
{
  "until_conditional_id": 1
}
```

```json
{
  "conditional_field_id": 1
}
```

```json
{
  "conditional_tuple_id": 1
}
```

```json
{
  "switch_id": 1
}
```

```json
{
  "switch_option_id": 1
}
```

```json
{
  "action_id": 1
}
```

```json
{
  "dependency_id": 1
}
```

```json
{
  "port_tuple_id": 1
}
```

```json
{
  "scope_id": 1
}
```

```json
{
  "user_type_id": 1
}
```

```json
{
  "copyright_id": 1
}
```
