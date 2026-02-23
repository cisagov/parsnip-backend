# Data Model

This reference lists the API field names used in the docx endpoints. Internal DB column names may differ.

## Parser
| Field | Type | Required | Notes |
| --- | --- | --- | --- |
| parser_id | int | yes | Primary key |
| parser_name | string | yes | Unique name |
| configuration_id | int | no | Links to `Configuration` |

## Configuration
| Field | Type | Required | Notes |
| --- | --- | --- | --- |
| configuration_id | int | yes | Primary key |
| entry_point | string | yes | Parser entry function |
| uses_tcp | bool | yes | Stored as `uses_tcp` in DB |
| uses_udp | bool | yes |  |
| uses_layer_2 | bool | yes |  |
| ethernet_protocol_number | int | no | Required when `uses_layer_2` is true |
| version | string | no |  |
| short_description | string | no |  |
| long_description | string | no |  |
| conversion_file | string | no |  |
| signature_file | string | no |  |
| gitignore | string | no |  |
| copyright_id | int | no | Linked copyright entry |
| user_types | array[int] | no | Associated user type ids |
| port_tuples | array[int] | no | Associated port tuple ids |

## PortTuple
| Field | Type | Required | Notes |
| --- | --- | --- | --- |
| port_tuple_id | int | yes | Primary key |
| tcp_or_udp | string | yes | Protocol value |
| number | int | yes | Port number |

## Scope
| Field | Type | Required | Notes |
| --- | --- | --- | --- |
| scope_id | int | yes | Primary key |
| name | string | yes |  |

## UserType
| Field | Type | Required | Notes |
| --- | --- | --- | --- |
| user_type_id | int | yes | Primary key |
| type_name | string | yes |  |
| function_name | string | no | Interpretation function |
| return_type | string | no | Return type |

## Copyright
| Field | Type | Required | Notes |
| --- | --- | --- | --- |
| copyright_id | int | yes | Primary key |
| copyright_holder_name | string | yes |  |
| copyright_contact_email | string | yes |  |
| license | string | yes |  |

## Enum
| Field | Type | Required | Notes |
| --- | --- | --- | --- |
| enum_id | int | yes | Primary key |
| enum_name | string | yes |  |
| enum_reference | string | no |  |
| enun_notes | string | no | Docx spelling |
| enum_size | int | yes | Must be one of 8, 16, 32, 64 |
| enum_endianness | string | no | `big` or `little` |
| enum_fields | array[int] | no | Enum value ids |

## EnumValue
| Field | Type | Required | Notes |
| --- | --- | --- | --- |
| enum_field_id | int | yes | Primary key |
| enum_field_name | string | yes |  |
| enum_field_value | string | no |  |
| enum_log_value | string | no |  |
| enum_field_note | string | no |  |

## Bitfield
| Field | Type | Required | Notes |
| --- | --- | --- | --- |
| bitfield_id | int | yes | Primary key |
| bitfield_name | string | yes |  |
| bitfield_reference | string | no |  |
| bitfield_note | string | no |  |
| bitfield_size | int | yes | Must be one of 8, 16, 32, 64 |
| bitfield_endianness | string | no | `big` or `little` |
| bitfield_fields | array[int] | no | Bitfield field ids |

## BitfieldField
| Field | Type | Required | Notes |
| --- | --- | --- | --- |
| bitfield_field_id | int | yes | Primary key |
| bitfield_field_name | string | yes |  |
| bitfield_field_description | string | no |  |
| bitfield_field_note | string | no |  |
| bitfield_field_type | string | yes | Must be in valid field types |
| bitfield_field_reference_type | string | no | Required for enum field types |
| bitfield_field_starting_bit | int | yes |  |
| bitfield_field_ending_bit | int | no | Defaults to starting bit when omitted |

## Object
| Field | Type | Required | Notes |
| --- | --- | --- | --- |
| object_id | int | yes | Primary key |
| object_name | string | yes |  |
| object_reference | string | no |  |
| object_note | string | no |  |
| log_independently | bool | yes |  |
| log_with_parent | bool | yes |  |
| object_fields | array[int] | no | Object field ids |

## ObjectField (List Shape)
| Field | Type | Required | Notes |
| --- | --- | --- | --- |
| object_field_id | int | yes | Primary key |
| object_field_offset | int | yes |  |
| object_field_name | string | yes |  |
| object_field_description | string | no |  |
| object_field_type | string | yes | Must be in valid field types |
| object_field_size | int | no |  |
| object_field_notes | string | no |  |
| object_field_reference_type | string | no |  |
| object_field_element_type | string | no |  |
| object_field_reference_scope | string | no |  |
| object_field_endianness | string | no |  |
| field_inputs | array[int] | no | Input ids |
| conditional_field | array[int] | no | Conditional field ids |
| field_until_conditional | array[int] | no | Until-conditional ids |

## ObjectField (Detail/Request Shape)
| Field | Type | Required | Notes |
| --- | --- | --- | --- |
| object_offset | int | yes |  |
| object_name | string | yes |  |
| object_description | string | no |  |
| object_type | string | yes | Must be in valid field types |
| object_size | int | no |  |
| object_notes | string | no |  |
| object_reference_type | string | no |  |
| object_element_type | string | no |  |
| object_reference_scope | string | no |  |
| object_endianness | string | no |  |
| inputs | array[int] | no | Input ids |
| conditional_field | array[int] | no | Conditional field ids |
| until_conditional | array[int] | no | Until-conditional ids |
| dependency | array[int] | no | Dependency ids |

## ConditionalField
| Field | Type | Required | Notes |
| --- | --- | --- | --- |
| conditional_field_id | int | yes | Primary key |
| conditional_and | bool | yes |  |
| conditional_or | bool | yes |  |
| conditional_tuples | array[int] | no | Tuple ids |

## ConditionalTuple
| Field | Type | Required | Notes |
| --- | --- | --- | --- |
| tuple_id | int | yes | Primary key |
| indicator | string | yes |  |
| operator | string | yes |  |
| value | int | yes |  |

## UntilConditional
| Field | Type | Required | Notes |
| --- | --- | --- | --- |
| until_conditional_id | int | yes | Primary key |
| condition_type | string | yes |  |
| indicator | string | yes |  |
| minus | int | yes |  |

## Input
| Field | Type | Required | Notes |
| --- | --- | --- | --- |
| input_id | int | yes | Primary key |
| source | string | yes |  |
| is_additional | bool | yes |  |

## Dependency
| Field | Type | Required | Notes |
| --- | --- | --- | --- |
| dependency_id | int | yes | Primary key |
| name | string | yes |  |
| type | string | yes |  |
| size | int | no |  |
| reference_type | string | no |  |
| scope | string | no |  |
| description | string | no |  |
| notes | string | no |  |
| endianness | string | no |  |

## Switch
| Field | Type | Required | Notes |
| --- | --- | --- | --- |
| switch_id | int | yes | Primary key |
| name | string | yes |  |
| switch_options | array[int] | no | Option ids |

## SwitchOption
| Field | Type | Required | Notes |
| --- | --- | --- | --- |
| option_id | int | yes | Primary key |
| value | string | yes |  |
| action | int | no | Switch action id |

## SwitchAction
| Field | Type | Required | Notes |
| --- | --- | --- | --- |
| action_id | int | yes | Primary key |
| action_name | string | yes |  |
| action_type | string | yes |  |
| reference_type | string | yes |  |
| scope | string | yes |  |
