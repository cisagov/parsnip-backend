# API Endpoints

Base URL: `http://localhost:5000`

List endpoints generally return a count + collection for docx-aligned routes, while legacy routes may return arrays or legacy shapes.

## Operational
- `GET /` - API index with a small “try” list
- `GET /health` - health check
- `GET /export_data` - legacy export file

## Parsers (docx-aligned)
- `GET /parsers` - list parsers
- `POST /parsers` - create a parser
- `GET /parsers/<parser_name>` - get a parser
- `PUT /parsers/<parser_name>` - update a parser
- `DELETE /parsers/<parser_name>` - delete a parser
- `GET /parsers/<parser_name>/configuration` - get linked configuration
- `POST /parsers/<parser_name>/configuration` - create and link a configuration
- `GET /parsers/<parser_name>/enums` - list parser-scoped enums
- `POST /parsers/<parser_name>/enums` - create parser-scoped enum

## Configuration Associations (docx-aligned)
- `GET /port_tuple` - list port tuples
- `POST /port_tuple` - create a port tuple
- `GET /scopes` - list scopes
- `POST /scopes` - create a scope
- `GET /user_types` - list user types
- `POST /user_types` - create a user type
- `GET /copyright` - list copyright entries
- `POST /copyright` - create a copyright entry
- `GET /configuration/<configuration_id>/port_tuple` - list port tuples for a configuration
- `POST /configuration/<configuration_id>/port_tuple` - add a port tuple to a configuration
- `GET /configuration/<configuration_id>/scope` - list scopes for a configuration
- `POST /configuration/<configuration_id>/scope` - add a scope to a configuration
- `GET /configuration/<configuration_id>/user_types` - list user types for a configuration
- `POST /configuration/<configuration_id>/user_types` - add a user type to a configuration
- `GET /configuration/<configuration_id>/copyright` - list copyrights for a configuration
- `POST /configuration/<configuration_id>/copyright` - add a copyright to a configuration

## Configurations (legacy)
- `GET /configurations` - list configurations
- `POST /configurations` - create a configuration
- `GET /configurations/<parser_name>` - get configuration by parser name
- `PUT /configurations/<parser_name>` - update configuration
- `DELETE /configurations/<parser_name>` - delete configuration
- `GET /configurations/<parser_name>/download` - download configuration export
- `GET /porttuples` - list port tuples (legacy)
- `GET /porttuples/<id>` - get a port tuple (legacy)
- `POST /porttuples` - create a port tuple (legacy)
- `PUT /porttuples/<id>` - update a port tuple (legacy)
- `DELETE /porttuples/<id>` - delete a port tuple (legacy)
- `GET /usertypes` - list user types (legacy)
- `GET /usertypes/<id>` - get a user type (legacy)
- `POST /usertypes` - create a user type (legacy)
- `PUT /usertypes/<id>` - update a user type (legacy)
- `DELETE /usertypes/<id>` - delete a user type (legacy)

## Enums (docx-aligned)
- `GET /enums` - list enums
- `POST /enums` - create enum
- `GET /enums/<enum_id>` - get enum
- `PUT /enums/<enum_id>` - update enum
- `DELETE /enums/<enum_id>` - delete enum
- `GET /enums/<enum_id>/enumvalues` - list enum values for an enum
- `POST /enums/<enum_id>/enumvalues` - add enum value to an enum
- `GET /enumvalues` - list enum values
- `POST /enumvalues` - create enum value
- `GET /enumvalues/<value_id>` - get enum value
- `PUT /enumvalues/<value_id>` - update enum value
- `DELETE /enumvalues/<value_id>` - delete enum value

## Enums (legacy compatibility)
- `GET /configurations/<parser_name>/enums` - list enums for a configuration
- `POST /configurations/<parser_name>/enums` - create enum in a configuration
- `GET /enums/<enum_id>/values` - list values (alias)
- `POST /enums/<enum_id>/values` - create value (alias)
- `POST /enums/<enum_id>/values/bulk` - bulk import enum values
- `GET /configurations/<parser_name>/enums/<enum_id>/values` - list values scoped to configuration
- `POST /configurations/<parser_name>/enums/<enum_id>/values` - add value scoped to configuration
- `POST /configurations/<parser_name>/enums/<enum_id>/values/bulk` - bulk import scoped values
- `GET /configurations/<parser_name>/enums/<enum_id>/values/<value_id>` - get scoped value
- `PUT /configurations/<parser_name>/enums/<enum_id>/values/<value_id>` - update scoped value
- `DELETE /configurations/<parser_name>/enums/<enum_id>/values/<value_id>` - delete scoped value
- `GET /enums/download` - download all enums (zip)
- `GET /configurations/<parser_name>/enums/download` - download configuration enums (zip)

## Bitfields (legacy)
- `GET /bitfields` - list bitfields
- `POST /bitfields` - create bitfield
- `GET /bitfields/<id>` - get bitfield
- `PUT /bitfields/<id>` - update bitfield
- `DELETE /bitfields/<id>` - delete bitfield
- `GET /configurations/<parser_name>/bitfields` - list bitfields for configuration
- `POST /configurations/<parser_name>/bitfields` - create configuration bitfield
- `GET /bitfields/<bitfield_id>/fields` - list bitfield fields
- `POST /bitfields/<bitfield_id>/fields` - add bitfield field
- `PUT /bitfield-fields/<field_id>` - update bitfield field
- `DELETE /bitfield-fields/<field_id>` - delete bitfield field
- `GET /configurations/<parser_name>/bitfields/<bitfield_id>/fields` - list fields scoped to configuration
- `POST /configurations/<parser_name>/bitfields/<bitfield_id>/fields` - add field scoped to configuration
- `GET /configurations/<parser_name>/bitfields/<bitfield_id>/fields/<field_id>` - get scoped field
- `PUT /configurations/<parser_name>/bitfields/<bitfield_id>/fields/<field_id>` - update scoped field
- `DELETE /configurations/<parser_name>/bitfields/<bitfield_id>/fields/<field_id>` - delete scoped field
- `GET /bitfields/download` - download all bitfields (zip)

## Objects (legacy)
- `GET /objects` - list object names
- `POST /objects` - create object
- `GET /objects/<name>` - get object by name
- `PUT /objects/<name>` - update object
- `DELETE /objects/<name>` - delete object
- `GET /configurations/<parser_name>/objects` - list object names for configuration
- `POST /configurations/<parser_name>/objects` - create configuration object
- `GET /objects/<object_id>/fields` - list object fields
- `POST /objects/<object_id>/fields` - add object field
- `POST /objects/<object_id>/fields/bulk` - bulk add object fields
- `PUT /object-fields/<field_id>` - update object field
- `DELETE /object-fields/<field_id>` - delete object field
- `POST /objects/<object_id>/dependencies` - add object dependency
- `GET /configurations/<parser_name>/objects/<object_id>/fields` - list scoped object fields
- `POST /configurations/<parser_name>/objects/<object_id>/fields` - add scoped object field
- `POST /configurations/<parser_name>/objects/<object_id>/fields/bulk` - bulk add scoped fields
- `GET /configurations/<parser_name>/objects/<object_id>/fields/<field_id>` - get scoped field
- `PUT /configurations/<parser_name>/objects/<object_id>/fields/<field_id>` - update scoped field
- `DELETE /configurations/<parser_name>/objects/<object_id>/fields/<field_id>` - delete scoped field
- `GET /objects/download` - download all objects (zip)
- `GET /configurations/<parser_name>/objects/download` - download configuration objects (zip)

## Switches (legacy)
- `GET /switches` - list switches
- `GET /switches/<switch_id>` - get switch
- `PUT /switches/<switch_id>` - update switch
- `DELETE /switches/<switch_id>` - delete switch
- `GET /objects/<object_id>/switches` - list switches for object
- `POST /objects/<object_id>/switches` - create switch for object
- `GET /switches/<switch_id>/dependencies` - list switch dependencies
- `POST /switches/<switch_id>/dependencies` - add switch dependency
- `DELETE /switch-dependencies/<dep_id>` - delete switch dependency
- `GET /switches/<switch_id>/options` - list switch options
- `POST /switches/<switch_id>/options` - add switch option
- `DELETE /switch-options/<option_id>` - delete switch option
- `GET /configurations/<parser_name>/objects/<object_id>/switches` - list switches scoped to configuration
- `POST /configurations/<parser_name>/objects/<object_id>/switches` - create scoped switch
- `GET /configurations/<parser_name>/objects/<object_id>/switches/<switch_id>/dependencies` - list scoped dependencies
- `POST /configurations/<parser_name>/objects/<object_id>/switches/<switch_id>/dependencies` - add scoped dependency
- `GET /configurations/<parser_name>/objects/<object_id>/switches/<switch_id>/options` - list scoped options
- `POST /configurations/<parser_name>/objects/<object_id>/switches/<switch_id>/options` - add scoped option
- `GET /switches/download` - download all switches (zip)
