# Blueprint Map

Canonical route details are generated into Scalar from the live Flask app. This page is a maintenance map showing which blueprint owns which route families after the parser/configuration realignment.

## `parsers_bp`

Owns parser lifecycle and parser-to-configuration wiring.

- `/parsers`
- `/parsers/{parser_id}`
- `/parsers/{parser_id}/configuration`

## `configuration_assoc_bp`

Owns configuration CRUD, configuration-scoped resources, and root CRUD for configuration-owned child records.

- `/configurations`
- `/configurations/{configuration_id}`
- `/port_tuples`
- `/port_tuples/{port_tuple_id}`
- `/scopes`
- `/scopes/{scope_id}`
- `/user_types`
- `/user_types/{user_type_id}`
- `/copyright_entries`
- `/copyright_entries/{copyright_id}`
- `/configurations/{configuration_id}/port_tuples`
- `/configurations/{configuration_id}/scopes`
- `/configurations/{configuration_id}/user_types`
- `/configurations/{configuration_id}/copyright_entries`

## `enums_bp`

Owns enum definitions, enum values, and parser-scoped enum association routes.

- `/enums`
- `/enums/{enum_id}`
- `/enum_values`
- `/enum_values/{value_id}`
- `/enums/{enum_id}/enum_values`
- `/parsers/{parser_id}/enums`

## `bitfields_bp`

Owns bitfield definitions, bitfield fields, and parser-scoped bitfield association routes.

- `/bitfields`
- `/bitfields/{bitfield_id}`
- `/bitfield_fields`
- `/bitfield_fields/{field_id}`
- `/bitfields/{bitfield_id}/bitfield_fields`
- `/parsers/{parser_id}/bitfields`

## `objects_bp`

Owns objects, object fields, and all object-field child resources.

- `/objects`
- `/objects/{object_id}`
- `/objects/{object_id}/object_fields`
- `/object_fields`
- `/object_fields/{field_id}`
- `/inputs`
- `/inputs/{input_id}`
- `/object_fields/{field_id}/inputs`
- `/conditional_fields`
- `/conditional_fields/{conditional_id}`
- `/object_fields/{field_id}/conditional_fields`
- `/conditional_tuples`
- `/conditional_tuples/{tuple_id}`
- `/conditional_fields/{conditional_id}/conditional_tuples`
- `/until_conditionals`
- `/until_conditionals/{until_id}`
- `/object_fields/{field_id}/until_conditionals`
- `/parsers/{parser_id}/objects`

## `switches_bp`

Owns switches, switch options, switch actions, and parser-scoped switch association routes.

- `/switches`
- `/switches/{switch_id}`
- `/switches/{switch_id}/switch_options`
- `/switch_options`
- `/switch_options/{option_id}`
- `/switch_options/{option_id}/switch_action`
- `/switch_actions`
- `/switch_actions/{action_id}`
- `/parsers/{parser_id}/switches`

## `dependencies_bp`

Owns dependency CRUD and the dedicated association routes for attaching dependencies to objects and switches.

- `/dependencies`
- `/dependencies/{dependency_id}`
- `/objects/{object_id}/dependencies`
- `/switches/{switch_id}/dependencies`

## Conventions

- Parser-scoped routes use `parser_id`, never `parser_name`.
- Item routes use specific path params such as `port_tuple_id`, `scope_id`, `user_type_id`, and `copyright_id`.
- Root child-resource routes create standalone records; parent/child association happens on the nested parent routes.
