# API Route Index

Canonical source of truth: [Official API Reference](api-reference.md).

This page is a short index only.

## Operational
- `GET /`
- `GET /health`

## Parsers
- `/parsers`
- `/parsers/<parser_name>`
- `/parsers/<parser_name>/configuration`
- `/parsers/<parser_name>/enums`
- `/parsers/<parser_name>/bitfields`
- `/parsers/<parser_name>/objects`
- `/parsers/<parser_name>/switches`

## Configuration + Associations
- `/port_tuples`
- `/scopes`
- `/user_types`
- `/copyright_entries`
- `/configurations/<configuration_id>/port_tuples`
- `/configurations/<configuration_id>/scopes`
- `/configurations/<configuration_id>/user_types`
- `/configurations/<configuration_id>/copyright_entries`

## Enums
- `/enums`
- `/enums/<enum_id>/enum_values`
- `/enum_values`

## Bitfields
- `/bitfields`
- `/bitfields/<bitfield_id>/bitfield_fields`
- `/bitfield_fields`

## Objects
- `/objects`
- `/objects/<object_id>/object_fields`
- `/object_fields`
- `/object_fields/<field_id>/inputs`
- `/inputs`
- `/object_fields/<field_id>/until_conditionals`
- `/until_conditionals`
- `/object_fields/<field_id>/conditional_fields`
- `/conditional_fields`
- `/conditional_fields/<conditional_id>/conditional_tuples`
- `/conditional_tuples`

## Switches
- `/switches`
- `/switches/<switch_id>/switch_options`
- `/switch_options`
- `/switch_options/<option_id>/switch_action`
- `/switch_actions`

## Dependencies
- `/dependencies`
- `/switches/<switch_id>/dependencies`
- `/objects/<object_id>/dependencies`
