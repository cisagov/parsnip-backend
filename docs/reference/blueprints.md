# API Endpoints

Base URL: `http://localhost:5000`

Responses follow the docx shapes (counts + collections where specified). Only docx-aligned routes are listed below.

## Operational
- `GET /` - API index with a small "try" list
- `GET /health` - health check

## Parsers
- `GET /parsers` - list parsers
- `POST /parsers` - create a parser
- `GET /parsers/<parser_name>` - get a parser
- `PUT /parsers/<parser_name>` - update a parser
- `DELETE /parsers/<parser_name>` - delete a parser
- `POST /parsers/<parser_name>` - create parser by name (body parser_name must match)
- `GET /parsers/<parser_name>/configuration` - get linked configuration
- `POST /parsers/<parser_name>/configuration` - create and link a configuration
- `PUT /parsers/<parser_name>/configuration` - update linked configuration
- `DELETE /parsers/<parser_name>/configuration` - delete linked configuration
- `GET /parsers/<parser_name>/enums` - list parser enums
- `POST /parsers/<parser_name>/enums` - create parser enum
- `PUT /parsers/<parser_name>/enums` - associate enum by id
- `DELETE /parsers/<parser_name>/enums` - disassociate enum by id
- `GET /parsers/<parser_name>/bitfields` - list parser bitfields
- `POST /parsers/<parser_name>/bitfields` - create parser bitfield
- `PUT /parsers/<parser_name>/bitfields` - associate bitfield by id
- `DELETE /parsers/<parser_name>/bitfields` - disassociate bitfield by id
- `GET /parsers/<parser_name>/objects` - list parser objects
- `POST /parsers/<parser_name>/objects` - create parser object
- `PUT /parsers/<parser_name>/objects` - associate object by id
- `DELETE /parsers/<parser_name>/objects` - disassociate object by id
- `GET /parsers/<parser_name>/switches` - list parser switches
- `POST /parsers/<parser_name>/switches` - create parser switch
- `PUT /parsers/<parser_name>/switches` - associate switch by id
- `DELETE /parsers/<parser_name>/switches` - disassociate switch by id

## Configuration Associations
- `GET /configuration/<configuration_id>/port_tuple` - list configuration port tuples
- `POST /configuration/<configuration_id>/port_tuple` - create configuration port tuple
- `PUT /configuration/<configuration_id>/port_tuple` - associate port tuple by id
- `DELETE /configuration/<configuration_id>/port_tuple` - disassociate port tuple by id
- `GET /configuration/<configuration_id>/scope` - list configuration scopes
- `POST /configuration/<configuration_id>/scope` - create configuration scope
- `PUT /configuration/<configuration_id>/scope` - associate scope by id
- `DELETE /configuration/<configuration_id>/scope` - disassociate scope by id
- `GET /configuration/<configuration_id>/user_types` - list configuration user types
- `POST /configuration/<configuration_id>/user_types` - create configuration user type
- `PUT /configuration/<configuration_id>/user_types` - associate user type by id
- `DELETE /configuration/<configuration_id>/user_types` - disassociate user type by id
- `GET /configuration/<configuration_id>/copyright` - get configuration copyright
- `POST /configuration/<configuration_id>/copyright` - create configuration copyright
- `PUT /configuration/<configuration_id>/copyright` - associate copyright by id
- `DELETE /configuration/<configuration_id>/copyright` - disassociate copyright by id

## Core Configuration Resources
- `GET /port_tuple` - list port tuples
- `POST /port_tuple` - create port tuple
- `GET /port_tuple/<port_tuple_id>` - get port tuple
- `PUT /port_tuple/<port_tuple_id>` - update port tuple
- `DELETE /port_tuple/<port_tuple_id>` - delete port tuple
- `GET /scopes` - list scopes
- `POST /scopes` - create scope
- `GET /scopes/<scope_id>` - get scope
- `PUT /scopes/<scope_id>` - update scope
- `DELETE /scopes/<scope_id>` - delete scope
- `GET /user_types` - list user types
- `POST /user_types` - create user type
- `GET /user_types/<user_type_id>` - get user type
- `PUT /user_types/<user_type_id>` - update user type
- `DELETE /user_types/<user_type_id>` - delete user type
- `GET /copyright` - list copyright entries
- `POST /copyright` - create copyright entry
- `GET /copyright/<copyright_id>` - get copyright entry
- `PUT /copyright/<copyright_id>` - update copyright entry
- `DELETE /copyright/<copyright_id>` - delete copyright entry

## Enums + EnumValues
- `GET /enums` - list enums
- `POST /enums` - create enum
- `GET /enums/<enum_id>` - get enum
- `PUT /enums/<enum_id>` - update enum
- `DELETE /enums/<enum_id>` - delete enum
- `GET /enums/<enum_id>/enumvalues` - list enum values for an enum
- `POST /enums/<enum_id>/enumvalues` - create enum value for an enum
- `PUT /enums/<enum_id>/enumvalues` - associate enum value by id
- `DELETE /enums/<enum_id>/enumvalues` - disassociate enum value by id
- `GET /enumvalues` - list enum values
- `POST /enumvalues` - create enum value
- `GET /enumvalues/<value_id>` - get enum value
- `PUT /enumvalues/<value_id>` - update enum value
- `DELETE /enumvalues/<value_id>` - delete enum value

## Bitfields + BitfieldFields
- `GET /bitfields` - list bitfields
- `POST /bitfields` - create bitfield
- `GET /bitfields/<bitfield_id>` - get bitfield
- `PUT /bitfields/<bitfield_id>` - update bitfield
- `DELETE /bitfields/<bitfield_id>` - delete bitfield
- `GET /bitfields/<bitfield_id>/bitfield_fields` - list bitfield fields for a bitfield
- `POST /bitfields/<bitfield_id>/bitfield_fields` - create bitfield field for a bitfield
- `PUT /bitfields/<bitfield_id>/bitfield_fields` - associate bitfield field by id
- `DELETE /bitfields/<bitfield_id>/bitfield_fields` - disassociate bitfield field by id
- `GET /bitfield_fields` - list bitfield fields
- `POST /bitfield_fields` - create bitfield field
- `GET /bitfield_fields/<bitfield_field_id>` - get bitfield field
- `PUT /bitfield_fields/<bitfield_field_id>` - update bitfield field
- `DELETE /bitfield_fields/<bitfield_field_id>` - delete bitfield field

## Objects + ObjectFields
- `GET /objects` - list objects
- `POST /objects` - create object
- `GET /objects/<object_id>` - get object
- `PUT /objects/<object_id>` - update object
- `DELETE /objects/<object_id>` - delete object
- `GET /objects/<object_id>/fields` - list object fields
- `POST /objects/<object_id>/fields` - create object field for an object
- `PUT /objects/<object_id>/fields` - associate object field by id
- `DELETE /objects/<object_id>/fields` - disassociate object field by id
- `GET /object_fields` - list object fields
- `POST /object_fields` - create object field
- `GET /object_fields/<object_field_id>` - get object field
- `PUT /object_fields/<object_field_id>` - update object field
- `DELETE /object_fields/<object_field_id>` - delete object field

## Inputs + Conditionals
- `GET /object_fields/<object_field_id>/inputs` - list inputs for an object field
- `POST /object_fields/<object_field_id>/inputs` - create input for an object field
- `PUT /object_fields/<object_field_id>/inputs` - associate input by id
- `DELETE /object_fields/<object_field_id>/inputs` - disassociate input by id
- `GET /inputs` - list inputs
- `POST /inputs` - create input
- `GET /inputs/<input_id>` - get input
- `PUT /inputs/<input_id>` - update input
- `DELETE /inputs/<input_id>` - delete input
- `GET /object_fields/<object_field_id>/until_conditionals` - list until-conditionals for a field
- `POST /object_fields/<object_field_id>/until_conditionals` - create until-conditional for a field
- `PUT /object_fields/<object_field_id>/until_conditionals` - associate until-conditional by id
- `DELETE /object_fields/<object_field_id>/until_conditionals` - disassociate until-conditional by id
- `GET /until_conditionals` - list until-conditionals
- `POST /until_conditionals` - create until-conditional
- `GET /until_conditionals/<until_conditional_id>` - get until-conditional
- `PUT /until_conditionals/<until_conditional_id>` - update until-conditional
- `DELETE /until_conditionals/<until_conditional_id>` - delete until-conditional
- `GET /object_fields/<object_field_id>/conditional_fields` - list conditional fields for a field
- `POST /object_fields/<object_field_id>/conditional_fields` - create conditional field for a field
- `PUT /object_fields/<object_field_id>/conditional_fields` - associate conditional field by id
- `DELETE /object_fields/<object_field_id>/conditional_fields` - disassociate conditional field by id
- `GET /conditional_fields` - list conditional fields
- `POST /conditional_fields` - create conditional field
- `GET /conditional_fields/<conditional_field_id>` - get conditional field
- `PUT /conditional_fields/<conditional_field_id>` - update conditional field
- `DELETE /conditional_fields/<conditional_field_id>` - delete conditional field
- `GET /conditional_fields/<conditional_field_id>/conditional_tuples` - list conditional tuples
- `POST /conditional_fields/<conditional_field_id>/conditional_tuples` - create conditional tuple
- `PUT /conditional_fields/<conditional_field_id>/conditional_tuples` - associate conditional tuple by id
- `DELETE /conditional_fields/<conditional_field_id>/conditional_tuples` - disassociate conditional tuple by id
- `GET /conditional_tuples` - list conditional tuples
- `POST /conditional_tuples` - create conditional tuple
- `GET /conditional_tuples/<conditional_tuple_id>` - get conditional tuple
- `PUT /conditional_tuples/<conditional_tuple_id>` - update conditional tuple
- `DELETE /conditional_tuples/<conditional_tuple_id>` - delete conditional tuple

## Switches + Options + Actions
- `GET /switches` - list switches
- `POST /switches` - create switch
- `GET /switches/<switch_id>` - get switch
- `PUT /switches/<switch_id>` - update switch
- `DELETE /switches/<switch_id>` - delete switch
- `GET /switches/<switch_id>/switch_options` - list switch options
- `POST /switches/<switch_id>/switch_options` - create switch option
- `PUT /switches/<switch_id>/switch_options` - associate switch option by id
- `DELETE /switches/<switch_id>/switch_options` - disassociate switch option by id
- `GET /switch_options` - list switch options
- `POST /switch_options` - create switch option
- `GET /switch_options/<switch_option_id>` - get switch option
- `PUT /switch_options/<switch_option_id>` - update switch option
- `DELETE /switch_options/<switch_option_id>` - delete switch option
- `GET /switch_options/<switch_option_id>/switch_action` - get switch action for an option
- `PUT /switch_options/<switch_option_id>/switch_action` - associate switch action by id
- `DELETE /switch_options/<switch_option_id>/switch_action` - disassociate switch action by id
- `GET /switch_actions` - list switch actions
- `POST /switch_actions` - create switch action
- `GET /switch_actions/<switch_action_id>` - get switch action
- `PUT /switch_actions/<switch_action_id>` - update switch action
- `DELETE /switch_actions/<switch_action_id>` - delete switch action

## Dependencies
- `GET /dependencies` - list dependencies
- `POST /dependencies` - create dependency
- `GET /dependencies/<dependency_id>` - get dependency
- `PUT /dependencies/<dependency_id>` - update dependency
- `DELETE /dependencies/<dependency_id>` - delete dependency
- `GET /dependencies/switch/<switch_id>` - list dependencies for a switch
- `PUT /dependencies/switch/<switch_id>` - associate dependency by id
- `DELETE /dependencies/switch/<switch_id>` - disassociate dependency by id
- `GET /dependencies/object/<object_id>` - list dependencies for an object
- `PUT /dependencies/object/<object_id>` - associate dependency by id
- `DELETE /dependencies/object/<object_id>` - disassociate dependency by id
