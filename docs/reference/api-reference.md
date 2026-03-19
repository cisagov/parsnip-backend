# API Contract Notes

Last updated: 2026-03-17

Base URL: `http://localhost:5000`

Scalar is the primary rendered reference. This document remains the detailed field-level contract notes.

For copy-ready JSON payload examples, see [Request/Response Forms](request-response-forms.md).

## Conventions

- Content type: JSON for all request/response bodies unless response is `204 No Content`.
- List endpoints use envelope keys in the form:
  - `num_<resource_plural>` (integer)
  - `<resource_plural>` (array)
- Singular `GET` endpoints return a single object and include its `<resource>_id` field.
- Association `PUT` and disassociation `DELETE` endpoints usually require an ID in the request body.
- Delete endpoints that remove a core resource return impacted IDs/names when relevant.
- Enums, bitfields, objects, and switches return `scope_id`. Their create/update bodies may omit `scope_id`, in which case the server resolves a default `general` scope.

## Primitive Types

- `int`: integer
- `string`: UTF-8 string
- `bool`: boolean
- `array[int]`: array of integers

## Response Object Schemas

### Parser
| Field | Type | Required |
| --- | --- | --- |
| `parser_id` | int | yes |
| `parser_name` | string | yes |
| `configuration_id` | int | no |
| `object_ids` | array[int] | yes |
| `enum_ids` | array[int] | yes |
| `switch_ids` | array[int] | yes |
| `bitfield_ids` | array[int] | yes |

### Configuration
| Field | Type | Required |
| --- | --- | --- |
| `configuration_id` | int | yes |
| `entry_point` | string | yes |
| `uses_tcp` | bool | yes |
| `uses_udp` | bool | yes |
| `uses_layer_2` | bool | yes |
| `ethernet_protocol_number` | int | no |
| `version` | string | no |
| `short_description` | string | no |
| `long_description` | string | no |
| `conversion_file` | string | no |
| `signature_file` | string | no |
| `gitignore` | string | no |
| `copyright_id` | int | no |
| `user_type_ids` | array[int] | yes |
| `port_tuple_ids` | array[int] | yes |

### PortTuple
| Field | Type | Required |
| --- | --- | --- |
| `port_tuple_id` | int | yes |
| `number` | int | yes |
| `tcp_or_udp` | string | yes |

### Scope
| Field | Type | Required |
| --- | --- | --- |
| `scope_id` | int | yes |
| `name` | string | yes |

### UserType
| Field | Type | Required |
| --- | --- | --- |
| `user_type_id` | int | yes |
| `type_name` | string | yes |
| `function_name` | string | no |
| `return_type` | string | no |

### CopyrightEntry
| Field | Type | Required |
| --- | --- | --- |
| `copyright_id` | int | yes |
| `copyright_holder_name` | string | yes |
| `copyright_contact_email` | string | yes |
| `license` | string | yes |

### Enum
| Field | Type | Required |
| --- | --- | --- |
| `enum_id` | int | yes |
| `scope_id` | int | yes |
| `enum_name` | string | yes |
| `enum_reference` | string | no |
| `enum_notes` | string | no |
| `enum_size` | int | yes |
| `enum_endianness` | string | no |
| `enum_value_ids` | array[int] | yes |

### EnumValue
| Field | Type | Required |
| --- | --- | --- |
| `enum_value_id` | int | yes |
| `enum_value_name` | string | yes |
| `enum_value` | string | yes |
| `enum_log_value` | string | yes |
| `enum_value_note` | string | no |

### Bitfield
| Field | Type | Required |
| --- | --- | --- |
| `bitfield_id` | int | yes |
| `scope_id` | int | yes |
| `bitfield_name` | string | yes |
| `bitfield_reference` | string | no |
| `bitfield_note` | string | no |
| `bitfield_size` | int | yes |
| `bitfield_endianness` | string | no |
| `bitfield_field_ids` | array[int] | yes |

### BitfieldField
| Field | Type | Required |
| --- | --- | --- |
| `bitfield_field_id` | int | yes |
| `bitfield_field_name` | string | yes |
| `bitfield_field_description` | string | no |
| `bitfield_field_note` | string | no |
| `bitfield_field_type` | string | yes |
| `bitfield_field_reference_type` | string | no |
| `bitfield_field_starting_bit` | int | yes |
| `bitfield_field_ending_bit` | int | no |

### Object
| Field | Type | Required |
| --- | --- | --- |
| `object_id` | int | yes |
| `scope_id` | int | yes |
| `object_name` | string | yes |
| `object_reference` | string | no |
| `object_note` | string | no |
| `log_independently` | bool | yes |
| `log_with_parent` | bool | yes |
| `object_field_ids` | array[int] | yes |

### ObjectField (list shape)
| Field | Type | Required |
| --- | --- | --- |
| `object_field_id` | int | yes |
| `object_field_offset` | int | yes |
| `object_field_name` | string | yes |
| `object_field_description` | string | no |
| `object_field_type` | string | yes |
| `object_field_size` | int | no |
| `object_field_notes` | string | no |
| `object_field_reference_type` | string | no |
| `object_field_element_type` | string | no |
| `object_field_reference_scope` | string | no |
| `object_field_endianness` | string | no |
| `input_ids` | array[int] | yes |
| `conditional_field_ids` | array[int] | yes |
| `until_conditional_ids` | array[int] | yes |

### ObjectFieldDetail (singular `GET /object_fields/<id>`)
| Field | Type | Required |
| --- | --- | --- |
| `object_field_id` | int | yes |
| `object_field_offset` | int | yes |
| `object_field_name` | string | yes |
| `object_field_description` | string | no |
| `object_field_type` | string | yes |
| `object_field_size` | int | no |
| `object_field_notes` | string | no |
| `object_field_reference_type` | string | no |
| `object_field_element_type` | string | no |
| `object_field_reference_scope` | string | no |
| `object_field_endianness` | string | no |
| `input_ids` | array[int] | yes |
| `conditional_field_ids` | array[int] | yes |
| `until_conditional_ids` | array[int] | yes |
| `dependency_ids` | array[int] | yes |

### Input
| Field | Type | Required |
| --- | --- | --- |
| `input_id` | int | yes |
| `source` | string | yes |
| `is_additional` | bool | yes |

### UntilConditional
| Field | Type | Required |
| --- | --- | --- |
| `until_conditional_id` | int | yes |
| `condition_type` | string | yes |
| `indicator` | string | yes |
| `minus` | int | yes |

### ConditionalField
| Field | Type | Required |
| --- | --- | --- |
| `conditional_field_id` | int | yes |
| `conditional_and` | bool | yes |
| `conditional_or` | bool | yes |
| `conditional_tuple_ids` | array[int] | yes |

### ConditionalTuple
| Field | Type | Required |
| --- | --- | --- |
| `conditional_tuple_id` | int | yes |
| `indicator` | string | yes |
| `operator` | string | yes |
| `value` | int | yes |

### Switch
| Field | Type | Required |
| --- | --- | --- |
| `switch_id` | int | yes |
| `scope_id` | int | yes |
| `switch_name` | string | yes |
| `switch_option_ids` | array[int] | yes |

### SwitchOption
| Field | Type | Required |
| --- | --- | --- |
| `switch_option_id` | int | yes |
| `switch_option_value` | string | yes |
| `action_id` | int | no |

### SwitchAction
| Field | Type | Required |
| --- | --- | --- |
| `switch_action_id` | int | yes |
| `switch_action_name` | string | yes |
| `switch_action_type` | string | yes |
| `switch_action_reference_type` | string | yes |
| `switch_action_scope` | string | yes |

### Dependency
| Field | Type | Required |
| --- | --- | --- |
| `dependency_id` | int | yes |
| `name` | string | yes |
| `type` | string | yes |
| `size` | int | no |
| `reference_type` | string | no |
| `scope` | string | no |
| `description` | string | no |
| `notes` | string | no |
| `endianness` | string | no |

## Canonical Request Schemas

### ParserCreateBody
| Field | Type | Required |
| --- | --- | --- |
| `parser_name` | string | yes |
| `configuration_id` | int | no |
| `object_ids` | array[int] | no |
| `enum_ids` | array[int] | no |
| `switch_ids` | array[int] | no |
| `bitfield_ids` | array[int] | no |

### ParserByPathCreateBody
| Field | Type | Required |
| --- | --- | --- |
| `parser_name` | string | no (if provided, must match URL) |
| `configuration_id` | int | no |
| `object_ids` | array[int] | no |
| `enum_ids` | array[int] | no |
| `switch_ids` | array[int] | no |
| `bitfield_ids` | array[int] | no |

### ParserUpdateBody
| Field | Type | Required |
| --- | --- | --- |
| `configuration_id` | int | no |
| `object_ids` | array[int] | no |
| `enum_ids` | array[int] | no |
| `switch_ids` | array[int] | no |
| `bitfield_ids` | array[int] | no |

### ConfigurationCreateBody
| Field | Type | Required |
| --- | --- | --- |
| `entry_point` | string | yes |
| `uses_tcp` | bool | yes |
| `uses_layer_2` | bool | yes |
| `uses_udp` | bool | yes |
| `ethernet_protocol_number` | int | conditionally required when `uses_layer_2=true` |
| `version` | string | no |
| `short_description` | string | no |
| `long_description` | string | no |
| `conversion_file` | string | no |
| `signature_file` | string | no |
| `gitignore` | string | no |
| `copyright_id` | int | no |
| `user_type_ids` | array[int] | no |
| `port_tuple_ids` | array[int] | no |

### ConfigurationUpdateBody
Same fields as `ConfigurationCreateBody`, all optional.

### PortTupleCreateUpdateBody
| Field | Type | Required |
| --- | --- | --- |
| `tcp_or_udp` | string | yes |
| `number` | int | yes |
| `configuration_id` | int | no (create only) |

### ScopeCreateUpdateBody
| Field | Type | Required |
| --- | --- | --- |
| `name` | string | yes |
| `configuration_id` | int | no (create only) |

### UserTypeCreateUpdateBody
| Field | Type | Required |
| --- | --- | --- |
| `type_name` | string | yes |
| `function_name` | string | no |
| `return_type` | string | no |
| `configuration_id` | int | no (create only) |

### CopyrightCreateUpdateBody
| Field | Type | Required |
| --- | --- | --- |
| `copyright_holder_name` | string | yes |
| `copyright_contact_email` | string | yes |
| `license` | string | yes |
| `configuration_id` | int | no (create only) |

### EnumCreateBody
| Field | Type | Required |
| --- | --- | --- |
| `enum_name` | string | yes |
| `enum_size` | int | yes |
| `scope_id` | int | no (defaults to `general` when omitted) |
| `enum_reference` | string | no |
| `enum_notes` | string | no |
| `enum_endianness` | string | no |
| `enum_value_ids` | array[int] | no |

### EnumUpdateBody
Same fields as `EnumCreateBody`, all optional.

### EnumValueCreateBody
| Field | Type | Required |
| --- | --- | --- |
| `enum_value_name` | string | yes |
| `enum_value` | string | yes |
| `enum_log_value` | string | yes |
| `enum_value_note` | string | no |

### EnumValueUpdateBody
Same fields as `EnumValueCreateBody`, all optional.

Enum-value ownership is controlled from the parent enum via `enum_value_ids` or `/enums/<enum_id>/enum_values`. `enum_id` is not accepted on enum-value create/update payloads.

### BitfieldCreateUpdateBody
| Field | Type | Required |
| --- | --- | --- |
| `bitfield_name` | string | yes |
| `bitfield_size` | int | yes |
| `scope_id` | int | no (defaults to `general` when omitted) |
| `bitfield_reference` | string | no |
| `bitfield_note` | string | no |
| `bitfield_endianness` | string | no |
| `bitfield_field_ids` | array[int] | no |

### BitfieldFieldCreateUpdateBody
| Field | Type | Required |
| --- | --- | --- |
| `bitfield_field_name` | string | yes |
| `bitfield_field_type` | string | yes |
| `bitfield_field_starting_bit` | int | yes |
| `bitfield_field_ending_bit` | int | no |
| `bitfield_field_description` | string | no |
| `bitfield_field_note` | string | no |
| `bitfield_field_reference_type` | string | conditionally required when type is `enum` |

Bitfield field association is controlled from the parent bitfield via `bitfield_field_ids` or `/bitfields/<bitfield_id>/bitfield_fields`. `bitfield_id` and `field_scope` are not accepted on bitfield-field payloads.

### ObjectCreateBody
| Field | Type | Required |
| --- | --- | --- |
| `object_name` | string | yes |
| `scope_id` | int | no (defaults to `general` when omitted) |
| `object_reference` | string | no |
| `object_note` | string | no |
| `log_independently` | bool | no |
| `log_with_parent` | bool | no |
| `object_field_ids` | array[int] | no |
| `dependency_ids` | array[int] | no (`POST /objects` only) |

### ObjectUpdateBody
| Field | Type | Required |
| --- | --- | --- |
| `object_name` | string | no |
| `scope_id` | int | no (null/omitted resolves to `general`) |
| `object_reference` | string | no |
| `object_note` | string | no |
| `log_independently` | bool | no |
| `log_with_parent` | bool | no |
| `object_field_ids` | array[int] | no |
| `dependency_ids` | array[int] | no |

### ObjectFieldCreateBody
| Field | Type | Required |
| --- | --- | --- |
| `object_field_offset` | int | yes |
| `object_field_name` | string | yes |
| `object_field_type` | string | yes |
| `object_field_description` | string | no |
| `object_field_size` | int | no |
| `object_field_notes` | string | no |
| `object_field_reference_type` | string | conditionally required for `enum/object/bitfield/switch` types |
| `object_field_element_type` | string | no |
| `object_field_reference_scope` | string | no |
| `object_field_endianness` | string | no |
| `input_ids` | array[int] | no |
| `conditional_field_ids` | array[int] | no |
| `until_conditional_ids` | array[int] | no |
| `dependency_ids` | array[int] | no |

### ObjectFieldUpdateBody
Same fields as `ObjectFieldCreateBody`, all optional.

### InputCreateUpdateBody
| Field | Type | Required |
| --- | --- | --- |
| `source` | string | yes |
| `is_additional` | bool | yes |
| `object_field_id` | int | no (`POST /inputs` only) |

### UntilConditionalCreateBody
| Field | Type | Required |
| --- | --- | --- |
| `condition_type` | string | yes |
| `indicator` | string | yes |
| `minus` | int | yes |
| `object_field_id` | int | no (`POST /until_conditionals` only) |

### UntilConditionalUpdateBody
| Field | Type | Required |
| --- | --- | --- |
| `condition_type` | string | no |
| `indicator` | string | no |
| `minus` | int | no |

### ConditionalFieldCreateBody
| Field | Type | Required |
| --- | --- | --- |
| `conditional_and` | bool | yes |
| `conditional_or` | bool | yes |
| `conditional_tuple_ids` | array[int] | no |
| `object_field_id` | int | no (`POST /conditional_fields` only) |

### ConditionalFieldUpdateBody
| Field | Type | Required |
| --- | --- | --- |
| `conditional_and` | bool | no |
| `conditional_or` | bool | no |
| `conditional_tuple_ids` | array[int] | no |

### ConditionalTupleCreateBody
| Field | Type | Required |
| --- | --- | --- |
| `indicator` | string | yes |
| `operator` | string | yes |
| `value` | int | yes |
| `conditional_field_id` | int | no (`POST /conditional_tuples` only) |

### ConditionalTupleUpdateBody
| Field | Type | Required |
| --- | --- | --- |
| `indicator` | string | no |
| `operator` | string | no |
| `value` | int | no |

### SwitchCreateBody
| Field | Type | Required |
| --- | --- | --- |
| `switch_name` | string | yes |
| `scope_id` | int | no (defaults to `general` when omitted) |
| `switch_option_ids` | array[int] | yes |

### SwitchUpdateBody
| Field | Type | Required |
| --- | --- | --- |
| `switch_name` | string | no |
| `scope_id` | int | no (null/omitted resolves to `general`) |
| `switch_option_ids` | array[int] | no |

### SwitchOptionCreateBody
| Field | Type | Required |
| --- | --- | --- |
| `switch_option_value` | string | yes |
| `action_id` | int | yes |

### SwitchOptionUpdateBody
| Field | Type | Required |
| --- | --- | --- |
| `switch_option_value` | string | yes |

### SwitchActionCreateBody
| Field | Type | Required |
| --- | --- | --- |
| `switch_action_name` | string | yes |
| `switch_action_type` | string | yes |
| `switch_action_reference_type` | string | yes |
| `switch_action_scope` | string | yes |

### SwitchActionUpdateBody
| Field | Type | Required |
| --- | --- | --- |
| `switch_action_name` | string | no |
| `switch_action_type` | string | no |
| `switch_action_reference_type` | string | no |
| `switch_action_scope` | string | no |

### DependencyCreateBody
| Field | Type | Required |
| --- | --- | --- |
| `name` | string | yes |
| `type` | string | yes |
| `size` | int | no |
| `reference_type` | string | conditionally required for `enum/object/bitfield/switch` types |
| `scope` | string | conditionally required for `enum/object/bitfield/switch` types |
| `description` | string | no |
| `notes` | string | no |
| `endianness` | string | no |
| `switch_id` | int | no |
| `object_id` | int | no |

### DependencyUpdateBody
Same fields as `DependencyCreateBody`, all optional.

### Association Body Schemas

These are for dedicated association endpoints only. For example, `{ "enum_id": int }` is used by parser/enum association routes, not by enum-value create/update payloads.

- `{ "enum_id": int }`
- `{ "object_id": int }`
- `{ "bitfield_id": int }`
- `{ "switch_id": int }`
- `{ "enum_value_id": int }`
- `{ "bitfield_field_id": int }`
- `{ "object_field_id": int }`
- `{ "input_id": int }`
- `{ "until_conditional_id": int }`
- `{ "conditional_field_id": int }`
- `{ "conditional_tuple_id": int }`
- `{ "switch_option_id": int }`
- `{ "action_id": int }`
- `{ "dependency_id": int }`
- `{ "port_tuple_id": int }`
- `{ "scope_id": int }`
- `{ "user_type_id": int }`
- `{ "copyright_id": int }`

## Route Matrix

### Operational
| Method | Path | Description | Request Body | Success Response |
| --- | --- | --- | --- | --- |
| `GET` | `/` | API index | none | `200` object with `message`, `try` |
| `GET` | `/health` | Health check | none | `200` `{ "status": "ok" }` |

### Parsers
| Method | Path | Description | Request Body | Success Response |
| --- | --- | --- | --- | --- |
| `GET` | `/parsers` | List parsers | none | `200` `{ num_parsers, parsers: Parser[] }` |
| `POST` | `/parsers` | Create parser | `ParserCreateBody` | `201` `{ parser_id }` |
| `GET` | `/parsers/<parser_name>` | Get parser by name | none | `200` `Parser` |
| `PUT` | `/parsers/<parser_name>` | Update parser associations | `ParserUpdateBody` | `200` `{ parser_id }` |
| `POST` | `/parsers/<parser_name>` | Create parser by URL name | `ParserByPathCreateBody` | `201` `{ parser_id }` |
| `DELETE` | `/parsers/<parser_name>` | Delete parser | none | `204` no body |
| `GET` | `/parsers/<parser_name>/configuration` | Get linked configuration | none | `200` `Configuration` |
| `POST` | `/parsers/<parser_name>/configuration` | Create linked configuration | `ConfigurationCreateBody` | `201` `{ configuration_id }` |
| `PUT` | `/parsers/<parser_name>/configuration` | Update linked configuration | `ConfigurationUpdateBody` | `200` `{ configuration_id }` |
| `DELETE` | `/parsers/<parser_name>/configuration` | Delete linked configuration | none | `204` no body |

### Parser ↔ Enums
| Method | Path | Description | Request Body | Success Response |
| --- | --- | --- | --- | --- |
| `GET` | `/parsers/<parser_name>/enums` | List parser enums | none | `200` `{ num_enums, enums: Enum[] }` |
| `POST` | `/parsers/<parser_name>/enums` | Create parser enum | `EnumCreateBody` | `201` `{ enum_id }` |
| `PUT` | `/parsers/<parser_name>/enums` | Associate existing enum | `{ enum_id }` | `204` no body |
| `DELETE` | `/parsers/<parser_name>/enums` | Disassociate enum | `{ enum_id }` | `204` no body |

### Parser ↔ Bitfields
| Method | Path | Description | Request Body | Success Response |
| --- | --- | --- | --- | --- |
| `GET` | `/parsers/<parser_name>/bitfields` | List parser bitfields | none | `200` `{ num_bitfields, bitfields: Bitfield[] }` |
| `POST` | `/parsers/<parser_name>/bitfields` | Create parser bitfield | `BitfieldCreateUpdateBody` | `201` `{ bitfield_id }` |
| `PUT` | `/parsers/<parser_name>/bitfields` | Associate existing bitfield | `{ bitfield_id }` | `204` no body |
| `DELETE` | `/parsers/<parser_name>/bitfields` | Disassociate bitfield | `{ bitfield_id }` | `204` no body |

### Parser ↔ Objects
| Method | Path | Description | Request Body | Success Response |
| --- | --- | --- | --- | --- |
| `GET` | `/parsers/<parser_name>/objects` | List parser objects | none | `200` `{ num_objects, objects: Object[] }` |
| `POST` | `/parsers/<parser_name>/objects` | Create parser object | `ObjectCreateBody` | `201` `{ object_id }` |
| `PUT` | `/parsers/<parser_name>/objects` | Associate existing object | `{ object_id }` | `204` no body |
| `DELETE` | `/parsers/<parser_name>/objects` | Disassociate object | `{ object_id }` | `204` no body |

### Parser ↔ Switches
| Method | Path | Description | Request Body | Success Response |
| --- | --- | --- | --- | --- |
| `GET` | `/parsers/<parser_name>/switches` | List parser switches | none | `200` `{ num_switches, switches: Switch[] }` |
| `POST` | `/parsers/<parser_name>/switches` | Create parser switch | `SwitchCreateBody` | `201` `{ switch_id }` |
| `PUT` | `/parsers/<parser_name>/switches` | Associate existing switch | `{ switch_id }` | `204` no body |
| `DELETE` | `/parsers/<parser_name>/switches` | Disassociate switch | `{ switch_id }` | `204` no body |

### Core Configuration Resources
| Method | Path | Description | Request Body | Success Response |
| --- | --- | --- | --- | --- |
| `GET` | `/port_tuples` | List port tuples | none | `200` `{ num_port_tuples, port_tuples: PortTuple[] }` |
| `POST` | `/port_tuples` | Create port tuple | `PortTupleCreateUpdateBody` | `201` `{ port_tuple_id }` |
| `GET` | `/port_tuples/<id>` | Get port tuple | none | `200` `PortTuple` |
| `PUT` | `/port_tuples/<id>` | Update port tuple | `PortTupleCreateUpdateBody` | `204` no body |
| `DELETE` | `/port_tuples/<id>` | Delete port tuple | none | `200` `{ impacted_parser_names: string[] }` |
| `GET` | `/scopes` | List scopes | none | `200` `{ num_scopes, scopes: Scope[] }` |
| `POST` | `/scopes` | Create scope | `ScopeCreateUpdateBody` | `201` `{ scope_id }` |
| `GET` | `/scopes/<id>` | Get scope | none | `200` `Scope` |
| `PUT` | `/scopes/<id>` | Update scope | `ScopeCreateUpdateBody` | `204` no body |
| `DELETE` | `/scopes/<id>` | Delete scope | none | `200` `{ impacted_parser_names: string[] }` |
| `GET` | `/user_types` | List user types | none | `200` `{ num_user_types, user_types: UserType[] }` |
| `POST` | `/user_types` | Create user type | `UserTypeCreateUpdateBody` | `201` `{ user_type_id }` |
| `GET` | `/user_types/<id>` | Get user type | none | `200` `UserType` |
| `PUT` | `/user_types/<id>` | Update user type | `UserTypeCreateUpdateBody` | `204` no body |
| `DELETE` | `/user_types/<id>` | Delete user type | none | `200` `{ impacted_parser_names: string[] }` |
| `GET` | `/copyright_entries` | List copyright entries | none | `200` `{ num_copyright_entries, copyright_entries: CopyrightEntry[] }` |
| `POST` | `/copyright_entries` | Create copyright entry | `CopyrightCreateUpdateBody` | `201` `{ copyright_id }` |
| `GET` | `/copyright_entries/<id>` | Get copyright entry | none | `200` `CopyrightEntry` |
| `PUT` | `/copyright_entries/<id>` | Update copyright entry | `CopyrightCreateUpdateBody` | `204` no body |
| `DELETE` | `/copyright_entries/<id>` | Delete copyright entry | none | `200` `{ impacted_parser_names: string[] }` |

### Configuration Associations
| Method | Path | Description | Request Body | Success Response |
| --- | --- | --- | --- | --- |
| `GET` | `/configurations/<configuration_id>/port_tuples` | List configuration port tuples | none | `200` `{ num_port_tuples, port_tuples: PortTuple[] }` |
| `POST` | `/configurations/<configuration_id>/port_tuples` | Create configuration port tuple | `PortTupleCreateUpdateBody` | `201` `{ port_tuple_id }` |
| `PUT` | `/configurations/<configuration_id>/port_tuples` | Associate port tuple | `{ port_tuple_id }` | `204` no body |
| `DELETE` | `/configurations/<configuration_id>/port_tuples` | Disassociate port tuple | `{ port_tuple_id }` | `204` no body |
| `GET` | `/configurations/<configuration_id>/scopes` | List configuration scopes | none | `200` `{ num_scopes, scopes: Scope[] }` |
| `POST` | `/configurations/<configuration_id>/scopes` | Create configuration scope | `ScopeCreateUpdateBody` | `201` `{ scope_id }` |
| `PUT` | `/configurations/<configuration_id>/scopes` | Associate scope | `{ scope_id }` | `204` no body |
| `DELETE` | `/configurations/<configuration_id>/scopes` | Disassociate scope | `{ scope_id }` | `204` no body |
| `GET` | `/configurations/<configuration_id>/user_types` | List configuration user types | none | `200` `{ num_user_types, user_types: UserType[] }` |
| `POST` | `/configurations/<configuration_id>/user_types` | Create configuration user type | `UserTypeCreateUpdateBody` | `201` `{ user_type_id }` |
| `PUT` | `/configurations/<configuration_id>/user_types` | Associate user type | `{ user_type_id }` | `204` no body |
| `DELETE` | `/configurations/<configuration_id>/user_types` | Disassociate user type | `{ user_type_id }` | `204` no body |
| `GET` | `/configurations/<configuration_id>/copyright_entries` | List configuration copyright entries | none | `200` `{ num_copyright_entries, copyright_entries: CopyrightEntry[] }` |
| `POST` | `/configurations/<configuration_id>/copyright_entries` | Create configuration copyright | `CopyrightCreateUpdateBody` | `201` `{ copyright_id }` |
| `PUT` | `/configurations/<configuration_id>/copyright_entries` | Associate copyright | `{ copyright_id }` | `204` no body |
| `DELETE` | `/configurations/<configuration_id>/copyright_entries` | Disassociate copyright | `{ copyright_id }` | `204` no body |

### Enums
| Method | Path | Description | Request Body | Success Response |
| --- | --- | --- | --- | --- |
| `GET` | `/enums` | List enums | none | `200` `{ num_enums, enums: Enum[] }` |
| `POST` | `/enums` | Create enum | `EnumCreateBody` | `201` `{ enum_id }` |
| `GET` | `/enums/<enum_id>` | Get enum | none | `200` `Enum` |
| `PUT` | `/enums/<enum_id>` | Update enum | `EnumUpdateBody` | `204` no body |
| `DELETE` | `/enums/<enum_id>` | Delete enum | none | `200` `{ impacted_parser_names: string[] }` |
| `GET` | `/enums/<enum_id>/enum_values` | List enum values for enum | none | `200` `{ num_enum_values, enum_values: EnumValue[] }` |
| `POST` | `/enums/<enum_id>/enum_values` | Create enum value under enum | `EnumValueCreateBody` | `201` `{ enum_value_id }` |
| `PUT` | `/enums/<enum_id>/enum_values` | Associate enum value | `{ enum_value_id }` | `204` no body |
| `DELETE` | `/enums/<enum_id>/enum_values` | Disassociate enum value | `{ enum_value_id }` | `204` no body |
| `GET` | `/enum_values` | List enum values | none | `200` `{ num_enum_values, enum_values: EnumValue[] }` |
| `POST` | `/enum_values` | Create enum value | `EnumValueCreateBody` | `201` `{ enum_value_id }` |
| `GET` | `/enum_values/<value_id>` | Get enum value | none | `200` `EnumValue` |
| `PUT` | `/enum_values/<value_id>` | Update enum value | `EnumValueUpdateBody` | `204` no body |
| `DELETE` | `/enum_values/<value_id>` | Delete enum value | none | `200` `{ impacted_enum_ids: int[] }` |

### Bitfields
| Method | Path | Description | Request Body | Success Response |
| --- | --- | --- | --- | --- |
| `GET` | `/bitfields` | List bitfields | none | `200` `{ num_bitfields, bitfields: Bitfield[] }` |
| `POST` | `/bitfields` | Create bitfield | `BitfieldCreateUpdateBody` | `201` `{ bitfield_id }` |
| `GET` | `/bitfields/<bitfield_id>` | Get bitfield | none | `200` `Bitfield` |
| `PUT` | `/bitfields/<bitfield_id>` | Update bitfield | `BitfieldCreateUpdateBody` | `204` no body |
| `DELETE` | `/bitfields/<bitfield_id>` | Delete bitfield | none | `200` `{ impacted_parser_names: string[] }` |
| `GET` | `/bitfields/<bitfield_id>/bitfield_fields` | List bitfield fields for bitfield | none | `200` `{ num_bitfield_fields, bitfield_fields: BitfieldField[] }` |
| `POST` | `/bitfields/<bitfield_id>/bitfield_fields` | Create bitfield field under bitfield | `BitfieldFieldCreateUpdateBody` | `201` `{ bitfield_field_id }` |
| `PUT` | `/bitfields/<bitfield_id>/bitfield_fields` | Associate bitfield field | `{ bitfield_field_id }` | `204` no body |
| `DELETE` | `/bitfields/<bitfield_id>/bitfield_fields` | Disassociate bitfield field | `{ bitfield_field_id }` | `204` no body |
| `GET` | `/bitfield_fields` | List bitfield fields | none | `200` `{ num_bitfield_fields, bitfield_fields: BitfieldField[] }` |
| `POST` | `/bitfield_fields` | Create bitfield field | `BitfieldFieldCreateUpdateBody` | `201` `{ bitfield_field_id }` |
| `GET` | `/bitfield_fields/<field_id>` | Get bitfield field | none | `200` `BitfieldField` |
| `PUT` | `/bitfield_fields/<field_id>` | Update bitfield field | `BitfieldFieldCreateUpdateBody` | `204` no body |
| `DELETE` | `/bitfield_fields/<field_id>` | Delete bitfield field | none | `200` `{ impacted_bitfield_ids: int[] }` |

### Objects and Object Fields
| Method | Path | Description | Request Body | Success Response |
| --- | --- | --- | --- | --- |
| `GET` | `/objects` | List objects | none | `200` `{ num_objects, objects: Object[] }` |
| `POST` | `/objects` | Create object | `ObjectCreateBody` | `201` `{ object_id }` |
| `GET` | `/objects/<object_id>` | Get object | none | `200` `Object` |
| `PUT` | `/objects/<object_id>` | Update object | `ObjectUpdateBody` | `204` no body |
| `DELETE` | `/objects/<object_id>` | Delete object | none | `200` `{ impacted_parser_names: string[] }` |
| `GET` | `/objects/<object_id>/object_fields` | List object fields for object | none | `200` `{ num_object_fields, object_fields: ObjectField[] }` |
| `POST` | `/objects/<object_id>/object_fields` | Create object field under object | `ObjectFieldCreateBody` | `201` `{ object_field_id }` |
| `PUT` | `/objects/<object_id>/object_fields` | Associate object field | `{ object_field_id }` | `204` no body |
| `DELETE` | `/objects/<object_id>/object_fields` | Disassociate object field | `{ object_field_id }` | `204` no body |
| `GET` | `/object_fields` | List object fields | none | `200` `{ num_object_fields, object_fields: ObjectField[] }` |
| `POST` | `/object_fields` | Create object field | `ObjectFieldCreateBody` | `201` `{ object_field_id }` |
| `GET` | `/object_fields/<field_id>` | Get object field detail | none | `200` `ObjectFieldDetail` |
| `PUT` | `/object_fields/<field_id>` | Update object field | `ObjectFieldUpdateBody` | `204` no body |
| `DELETE` | `/object_fields/<field_id>` | Delete object field | none | `200` `{ impacted_object_ids: int[] }` |

### Inputs
| Method | Path | Description | Request Body | Success Response |
| --- | --- | --- | --- | --- |
| `GET` | `/object_fields/<field_id>/inputs` | List inputs for object field | none | `200` `{ num_inputs, inputs: Input[] }` |
| `POST` | `/object_fields/<field_id>/inputs` | Create input under object field | `InputCreateUpdateBody` | `201` `{ input_id }` |
| `PUT` | `/object_fields/<field_id>/inputs` | Associate input | `{ input_id }` | `204` no body |
| `DELETE` | `/object_fields/<field_id>/inputs` | Disassociate input | `{ input_id }` | `204` no body |
| `GET` | `/inputs` | List inputs | none | `200` `{ num_inputs, inputs: Input[] }` |
| `POST` | `/inputs` | Create input | `InputCreateUpdateBody` | `201` `{ input_id }` |
| `GET` | `/inputs/<input_id>` | Get input | none | `200` `Input` |
| `PUT` | `/inputs/<input_id>` | Update input | `InputCreateUpdateBody` | `204` no body |
| `DELETE` | `/inputs/<input_id>` | Delete input | none | `200` `{ impacted_object_field_ids: int[] }` |

### Until Conditionals
| Method | Path | Description | Request Body | Success Response |
| --- | --- | --- | --- | --- |
| `GET` | `/object_fields/<field_id>/until_conditionals` | List until conditionals for object field | none | `200` `{ num_until_conditionals, until_conditionals: UntilConditional[] }` |
| `POST` | `/object_fields/<field_id>/until_conditionals` | Create until conditional under object field | `UntilConditionalCreateBody` | `201` `{ until_conditional_id }` |
| `PUT` | `/object_fields/<field_id>/until_conditionals` | Associate until conditional | `{ until_conditional_id }` | `204` no body |
| `DELETE` | `/object_fields/<field_id>/until_conditionals` | Disassociate until conditional | `{ until_conditional_id }` | `204` no body |
| `GET` | `/until_conditionals` | List until conditionals | none | `200` `{ num_until_conditionals, until_conditionals: UntilConditional[] }` |
| `POST` | `/until_conditionals` | Create until conditional | `UntilConditionalCreateBody` | `201` `{ until_conditional_id }` |
| `GET` | `/until_conditionals/<until_id>` | Get until conditional | none | `200` `UntilConditional` |
| `PUT` | `/until_conditionals/<until_id>` | Update until conditional | `UntilConditionalUpdateBody` | `204` no body |
| `DELETE` | `/until_conditionals/<until_id>` | Delete until conditional | none | `200` `{ impacted_object_field_ids: int[] }` |

### Conditional Fields and Tuples
| Method | Path | Description | Request Body | Success Response |
| --- | --- | --- | --- | --- |
| `GET` | `/object_fields/<field_id>/conditional_fields` | List conditional fields for object field | none | `200` `{ num_conditional_fields, conditional_fields: ConditionalField[] }` |
| `POST` | `/object_fields/<field_id>/conditional_fields` | Create conditional field under object field | `ConditionalFieldCreateBody` | `201` `{ conditional_field_id }` |
| `PUT` | `/object_fields/<field_id>/conditional_fields` | Associate conditional field | `{ conditional_field_id }` | `204` no body |
| `DELETE` | `/object_fields/<field_id>/conditional_fields` | Disassociate conditional field | `{ conditional_field_id }` | `204` no body |
| `GET` | `/conditional_fields` | List conditional fields | none | `200` `{ num_conditional_fields, conditional_fields: ConditionalField[] }` |
| `POST` | `/conditional_fields` | Create conditional field | `ConditionalFieldCreateBody` | `201` `{ conditional_field_id }` |
| `GET` | `/conditional_fields/<conditional_id>` | Get conditional field | none | `200` `ConditionalField` |
| `PUT` | `/conditional_fields/<conditional_id>` | Update conditional field | `ConditionalFieldUpdateBody` | `204` no body |
| `DELETE` | `/conditional_fields/<conditional_id>` | Delete conditional field | none | `200` `{ impacted_object_field_ids: int[] }` |
| `GET` | `/conditional_fields/<conditional_id>/conditional_tuples` | List conditional tuples for conditional field | none | `200` `{ num_conditional_tuples, conditional_tuples: ConditionalTuple[] }` |
| `POST` | `/conditional_fields/<conditional_id>/conditional_tuples` | Create conditional tuple under conditional field | `ConditionalTupleCreateBody` | `201` `{ conditional_tuple_id }` |
| `PUT` | `/conditional_fields/<conditional_id>/conditional_tuples` | Associate conditional tuple | `{ conditional_tuple_id }` | `204` no body |
| `DELETE` | `/conditional_fields/<conditional_id>/conditional_tuples` | Disassociate conditional tuple | `{ conditional_tuple_id }` | `204` no body |
| `GET` | `/conditional_tuples` | List conditional tuples | none | `200` `{ num_conditional_tuples, conditional_tuples: ConditionalTuple[] }` |
| `POST` | `/conditional_tuples` | Create conditional tuple | `ConditionalTupleCreateBody` | `201` `{ conditional_tuple_id }` |
| `GET` | `/conditional_tuples/<tuple_id>` | Get conditional tuple | none | `200` `ConditionalTuple` |
| `PUT` | `/conditional_tuples/<tuple_id>` | Update conditional tuple | `ConditionalTupleUpdateBody` | `204` no body |
| `DELETE` | `/conditional_tuples/<tuple_id>` | Delete conditional tuple | none | `200` `{ impacted_conditional_field_ids: int[] }` |

### Switches, Options, Actions
| Method | Path | Description | Request Body | Success Response |
| --- | --- | --- | --- | --- |
| `GET` | `/switches` | List switches | none | `200` `{ num_switches, switches: Switch[] }` |
| `POST` | `/switches` | Create switch | `SwitchCreateBody` | `201` `{ switch_id }` |
| `GET` | `/switches/<switch_id>` | Get switch | none | `200` `Switch` |
| `PUT` | `/switches/<switch_id>` | Update switch | `SwitchUpdateBody` | `204` no body |
| `DELETE` | `/switches/<switch_id>` | Delete switch | none | `200` `{ impacted_parser_names: string[] }` |
| `GET` | `/switches/<switch_id>/switch_options` | List switch options for switch | none | `200` `{ num_switch_options, switch_options: SwitchOption[] }` |
| `POST` | `/switches/<switch_id>/switch_options` | Create switch option under switch | `SwitchOptionCreateBody` | `201` `{ switch_option_id }` |
| `PUT` | `/switches/<switch_id>/switch_options` | Associate switch option | `{ switch_option_id }` | `204` no body |
| `DELETE` | `/switches/<switch_id>/switch_options` | Disassociate switch option | `{ switch_option_id }` | `204` no body |
| `GET` | `/switch_options` | List switch options | none | `200` `{ num_switch_options, switch_options: SwitchOption[] }` |
| `POST` | `/switch_options` | Create switch option | `SwitchOptionCreateBody` | `201` `{ switch_option_id }` |
| `GET` | `/switch_options/<option_id>` | Get switch option | none | `200` `SwitchOption` |
| `PUT` | `/switch_options/<option_id>` | Update switch option value | `SwitchOptionUpdateBody` | `204` no body |
| `DELETE` | `/switch_options/<option_id>` | Delete switch option | none | `200` `{ impacted_switch_ids: int[] }` |
| `GET` | `/switch_options/<option_id>/switch_action` | Get action for option | none | `200` `SwitchAction` |
| `PUT` | `/switch_options/<option_id>/switch_action` | Associate action to option | `{ action_id }` | `204` no body |
| `DELETE` | `/switch_options/<option_id>/switch_action` | Disassociate action from option | `{ action_id }` | `204` no body |
| `GET` | `/switch_actions` | List switch actions | none | `200` `{ num_switch_actions, switch_actions: SwitchAction[] }` |
| `POST` | `/switch_actions` | Create switch action | `SwitchActionCreateBody` | `201` `{ switch_action_id }` |
| `GET` | `/switch_actions/<action_id>` | Get switch action | none | `200` `SwitchAction` |
| `PUT` | `/switch_actions/<action_id>` | Update switch action | `SwitchActionUpdateBody` | `204` no body |
| `DELETE` | `/switch_actions/<action_id>` | Delete switch action | none | `200` `{ impacted_switch_option_ids: int[] }` |

### Dependencies
| Method | Path | Description | Request Body | Success Response |
| --- | --- | --- | --- | --- |
| `GET` | `/dependencies` | List dependencies | none | `200` `{ num_dependencies, dependencies: Dependency[] }` |
| `POST` | `/dependencies` | Create dependency | `DependencyCreateBody` | `201` `{ dependency_id }` |
| `GET` | `/dependencies/<dependency_id>` | Get dependency | none | `200` `Dependency` |
| `PUT` | `/dependencies/<dependency_id>` | Update dependency | `DependencyUpdateBody` | `204` no body |
| `DELETE` | `/dependencies/<dependency_id>` | Delete dependency | none | `200` `{ impacted_object_ids: int[], impacted_switch_ids: int[] }` |
| `GET` | `/switches/<switch_id>/dependencies` | List switch dependencies | none | `200` `{ num_dependencies, dependencies: Dependency[] }` |
| `PUT` | `/switches/<switch_id>/dependencies` | Associate dependency to switch | `{ dependency_id }` | `204` no body |
| `DELETE` | `/switches/<switch_id>/dependencies` | Disassociate dependency from switch | `{ dependency_id }` | `204` no body |
| `GET` | `/objects/<object_id>/dependencies` | List object dependencies | none | `200` `{ num_dependencies, dependencies: Dependency[] }` |
| `PUT` | `/objects/<object_id>/dependencies` | Associate dependency to object | `{ dependency_id }` | `204` no body |
| `DELETE` | `/objects/<object_id>/dependencies` | Disassociate dependency from object | `{ dependency_id }` | `204` no body |

## Notes on Required vs Optional

- Some `PUT` routes are full-update style and still require all create-required fields (for example, `/port_tuples/<id>`, `/user_types/<id>`, `/bitfields/<id>`, `/bitfield_fields/<id>`).
- Some `PUT` routes are partial-update style and accept any subset (for example, `/objects/<id>`, `/object_fields/<id>`, `/switches/<id>`, `/switch_actions/<id>`, `/dependencies/<id>`).
- Validation is enforced in `api/validators.py`; tests for required/optional fields are in `test/validation/test_required_optional_fields.py`.
