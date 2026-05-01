# Validation Rules

Scalar is the field-level source of truth, but these are the validation rules most likely to surprise someone working against the API.

## Parser And Configuration Rules

- `POST /parsers`
  - Requires `parser_name`
- `PUT /parsers/{parser_id}`
  - Requires `parser_name`
- `POST /configurations`
  - Requires `entry_point`, `uses_tcp`, `uses_layer_2`, `uses_udp`, `version`
- `PUT /configurations/{configuration_id}`
  - Validates against the same required configuration field set
- `POST /parsers/{parser_id}/configuration`
  - Creates a new configuration and associates it with the parser
- `PUT /parsers/{parser_id}/configuration`
  - Requires `configuration_id`
  - Associates an existing configuration with the parser

## Configuration-Owned Child Rules

Root create routes no longer accept `configuration_id`:

- `POST /port_tuples`
- `POST /scopes`
- `POST /user_types`
- `POST /copyright_entries`

Use the nested routes instead:

- `/configurations/{configuration_id}/port_tuples`
- `/configurations/{configuration_id}/scopes`
- `/configurations/{configuration_id}/user_types`
- `/configurations/{configuration_id}/copyright_entries`

User type required fields:

- `POST /user_types`
- `PUT /user_types/{user_type_id}`
- `POST /configurations/{configuration_id}/user_types`

All require:

- `type_name`
- `function_name`
- `return_type`

## Enum Rules

Required on:

- `POST /enums`
- `PUT /enums/{enum_id}`
- `POST /parsers/{parser_id}/enums`

Required fields:

- `enum_name`
- `enum_reference`
- `enum_notes`
- `enum_size`
- `enum_endianness`

Enum value required on:

- `POST /enum_values`
- `PUT /enum_values/{value_id}`
- `POST /enums/{enum_id}/enum_values`

Required fields:

- `enum_value_name`
- `enum_value`
- `enum_log_value`
- `enum_value_note`

Also:

- `enum_value` is an unsigned integer stored in the database as `enum_values.field_value` (`numeric(20,0)` for exact unsigned 64-bit coverage). Numeric string input may be normalized for compatibility, but clients should send an integer.
- Standalone enum values must fit within the maximum supported enum width, `0` through `18446744073709551615`; association to a specific enum may further narrow that range based on `enum_size`.
- Values associated with an enum must fit within that enum's bit width. For example, an 8-bit enum accepts `0` through `255`.
- Values associated with the same enum must not reuse the same `enum_value` number.
- `POST /enum_values` must not include `enum_id`

## Bitfield Rules

Required on:

- `POST /bitfields`
- `PUT /bitfields/{bitfield_id}`
- `POST /parsers/{parser_id}/bitfields`

Required fields:

- `bitfield_name`
- `bitfield_size`
- `bitfield_endianness`
- `bitfield_reference`
- `bitfield_note`

Bitfield field required on:

- `POST /bitfield_fields`
- `PUT /bitfield_fields/{field_id}`
- `POST /bitfields/{bitfield_id}/bitfield_fields`

Required fields:

- `bitfield_field_name`
- `bitfield_field_description`
- `bitfield_field_note`
- `bitfield_field_type`
- `bitfield_field_reference_type`
- `bitfield_field_starting_bit`
- `bitfield_field_ending_bit`

Also:

- Bit indexes are zero-based and inclusive.
- A field's `bitfield_field_starting_bit` and `bitfield_field_ending_bit` must be within the parent bitfield size. For example, a 16-bit bitfield accepts indexes `0` through `15`.
- Fields associated with the same bitfield must not overlap.

## Object And Object-Field Rules

Required on:

- `POST /objects`
- `POST /parsers/{parser_id}/objects`

Required fields:

- `object_name`
- `object_reference`
- `object_note`
- `log_independently`
- `log_with_parent`

Disallowed on object/object-field create/update routes:

- `dependency_ids`

Dependencies must be attached through:

- `PUT /objects/{object_id}/dependencies`
- `PUT /switches/{switch_id}/dependencies`

## Child-Ownership Rules

These root create routes must not include their parent ID:

- `POST /inputs` must not include `object_field_id`
- `POST /conditional_fields` must not include `object_field_id`
- `POST /conditional_tuples` must not include `conditional_field_id`
- `POST /until_conditionals` must not include `object_field_id`

Association belongs on the parent-side routes:

- `/object_fields/{field_id}/inputs`
- `/object_fields/{field_id}/conditional_fields`
- `/conditional_fields/{conditional_id}/conditional_tuples`
- `/object_fields/{field_id}/until_conditionals`

## Conditional And Until Rules

`POST /conditional_fields` and `POST /object_fields/{field_id}/conditional_fields` require:

- `conditional_and`
- `conditional_or`
- `conditional_tuple_ids`

`PUT /conditional_fields/{conditional_id}` requires:

- `conditional_and`
- `conditional_or`

`POST /until_conditionals` and `POST /object_fields/{field_id}/until_conditionals` require:

- `condition_type`
- `indicator`

`minus` is optional on until-condition create routes.

`PUT /until_conditionals/{until_id}` requires:

- `condition_type`
- `indicator`

## Switch Rules

`PUT /switch_options/{option_id}` requires:

- `switch_option_value`
- `action_id`

## Verification

After changing validators or examples, validate the generated Scalar request bodies with:

```bash
./tooling/run-scalar-prefill-validation.sh
```
