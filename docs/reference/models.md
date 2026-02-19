# Data Model

All IDs are integer primary keys unless noted. Nullable fields are optional unless marked required.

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
| parser_name | string | yes | Unique name |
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
| scope | array[string] | no | Defaults to `general` |

## PortTuple
| Field | Type | Required | Notes |
| --- | --- | --- | --- |
| port_tuple_id | int | yes | Primary key |
| tcp_or_udp | string | yes | Protocol value |
| number | int | yes | Port number |
| configuration_id | int | no | Links to `Configuration` |

## Scope
| Field | Type | Required | Notes |
| --- | --- | --- | --- |
| scope_id | int | yes | Primary key |
| name | string | yes |  |
| configuration_id | int | no | Links to `Configuration` |

## UserType
| Field | Type | Required | Notes |
| --- | --- | --- | --- |
| user_type_id | int | yes | Primary key |
| type_name | string | yes |  |
| function_name | string | no | Interpretation function |
| return_type | string | no | Return type |
| configuration_id | int | no | Links to `Configuration` |

## Copyright
| Field | Type | Required | Notes |
| --- | --- | --- | --- |
| copyright_id | int | yes | Primary key |
| copyright_holder_name | string | yes |  |
| copyright_contact_email | string | yes |  |
| license | string | yes |  |
| configuration_id | int | no | Links to `Configuration` |

## Enum
| Field | Type | Required | Notes |
| --- | --- | --- | --- |
| enum_id | int | yes | Primary key (`id` column) |
| enum_name | string | yes |  |
| enum_reference | string | no |  |
| enum_notes | string | no |  |
| enum_size | int | yes | Must be one of 8, 16, 32, 64 |
| enum_endianness | string | no | `big` or `little` |
| parser_id | int | no | Links to `Parser` |

## EnumValue
| Field | Type | Required | Notes |
| --- | --- | --- | --- |
| enum_field_id | int | yes | Primary key (`id` column) |
| enum_id | int | no | Links to `Enum` |
| enum_field_name | string | yes |  |
| enum_field_value | string | no |  |
| enum_log_value | string | no |  |
| enum_field_note | string | no |  |

## Bitfield
| Field | Type | Required | Notes |
| --- | --- | --- | --- |
| id | int | yes | Primary key |
| configuration_id | int | no | Links to `Configuration` |
| bitfield_name | string | yes |  |
| bitfield_reference | string | no |  |
| bitfield_note | string | no |  |
| bitfield_size | int | yes | Must be one of 8, 16, 32, 64 |
| endianness | string | no | `big` or `little` |

## BitfieldField
| Field | Type | Required | Notes |
| --- | --- | --- | --- |
| id | int | yes | Primary key |
| bitfield_id | int | no | Links to `Bitfield` |
| field_name | string | yes |  |
| field_description | string | no |  |
| field_note | string | no |  |
| field_type | string | yes | Must be in valid field types |
| reference_type | string | no | Required for enum field types |
| field_scope | string | no |  |
| bit_range | string | no | Calculated from starting/ending bits |
| starting_bit | int | yes |  |
| ending_bit | int | no |  |

## Object
| Field | Type | Required | Notes |
| --- | --- | --- | --- |
| id | int | yes | Primary key |
| configuration_id | int | no | Links to `Configuration` |
| name | string | yes | Unique per configuration |
| reference | string | no |  |
| note | string | no |  |
| log_independently | bool | yes |  |
| log_with_parent | bool | yes |  |
| endianness | string | no |  |
| scope | string | yes | Defaults to `general` |

## ObjectField
| Field | Type | Required | Notes |
| --- | --- | --- | --- |
| id | int | yes | Primary key |
| object_id | int | no | Links to `Object` |
| offset | int | yes |  |
| name | string | yes |  |
| description | string | no |  |
| type | string | yes | Must be in valid field types |
| size | int | no |  |
| notes | string | no |  |
| reference_type | string | no | Required for enum/object/bitfield/switch types |
| element_type | string | no |  |
| reference_scope | string | no |  |
| endianness | string | no |  |
| inputs | json | no |  |
| additional_inputs | json | no |  |
| until_condition | json | no |  |

## ConditionalField
| Field | Type | Required | Notes |
| --- | --- | --- | --- |
| id | int | yes | Primary key |
| conditional_type | string | no |  |
| conditional_and | bool | no |  |
| conditional_or | bool | no |  |
| object_field_id | int | no | Links to `ObjectField` |

## ConditionalTuple
| Field | Type | Required | Notes |
| --- | --- | --- | --- |
| id | int | yes | Primary key |
| indicator | string | no |  |
| operator | string | no |  |
| value | int | no |  |
| conditional_field_id | int | no | Links to `ConditionalField` |

## UntilConditional
| Field | Type | Required | Notes |
| --- | --- | --- | --- |
| id | int | yes | Primary key |
| condition_type | string | no |  |
| indicator | string | no |  |
| minus | int | no |  |
| object_field_id | int | no | Links to `ObjectField` |

## Input
| Field | Type | Required | Notes |
| --- | --- | --- | --- |
| id | int | yes | Primary key |
| source | string | yes |  |
| is_additional | bool | yes |  |
| object_field_id | int | no | Links to `ObjectField` |

## Dependency
| Field | Type | Required | Notes |
| --- | --- | --- | --- |
| id | int | yes | Primary key |
| switch_id | int | no | Links to `Switch` |
| object_id | int | no | Links to `Object` |
| name | string | no |  |
| type | string | no |  |
| size | int | no |  |
| reference_type | string | no |  |
| scope | string | no |  |
| description | string | no |  |
| notes | string | no |  |
| endianness | string | no |  |

## Switch
| Field | Type | Required | Notes |
| --- | --- | --- | --- |
| id | int | yes | Primary key |
| name | string | yes |  |
| parser_id | int | no | Links to `Parser` |

## SwitchOption
| Field | Type | Required | Notes |
| --- | --- | --- | --- |
| id | int | yes | Primary key |
| switch_id | int | no | Links to `Switch` |
| value | string | yes |  |
| action_id | int | no | Links to `SwitchAction` |

## SwitchAction
| Field | Type | Required | Notes |
| --- | --- | --- | --- |
| id | int | yes | Primary key |
| action_name | string | yes |  |
| action_type | string | yes |  |
| reference_type | string | yes |  |
| scope | string | yes |  |
