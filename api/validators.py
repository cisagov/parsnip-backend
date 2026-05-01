from models import VALID_FIELD_TYPES, VALID_UINT_SIZES, VALID_ADDR_SIZES, VALID_ENDIANNESS, COMPLEX_TYPES


def validate_optional_scope_id(data, field_name='scope_id'):
    if field_name in data and data.get(field_name) is not None and not isinstance(data.get(field_name), int):
        return {"error": f"'{field_name}' must be an integer"}, 400
    return None, None


def required_missing_fields(data, required_fields):
    return [field for field in required_fields if field not in data or data.get(field) is None]


def coerce_enum_value_number(value):
    if isinstance(value, bool):
        return None
    if isinstance(value, int):
        return value
    if isinstance(value, str):
        stripped = value.strip()
        if stripped.isdecimal():
            return int(stripped)
    return None


def enum_max_value_for_size(size):
    return (1 << size) - 1


MAX_ENUM_VALUE = enum_max_value_for_size(64)


def validate_configuration_data(data, required_fields=None):
    if required_fields is None:
        required_fields = ['entry_point', 'uses_tcp', 'uses_layer_2', 'uses_udp']
    missing_fields = required_missing_fields(data, required_fields)

    if missing_fields:
        return {"error": f"Missing required fields: {', '.join(missing_fields)}"}, 400

    if not isinstance(data.get('entry_point'), str):
        return {"error": "'entry_point' must be a string"}, 400
    if not isinstance(data.get('uses_tcp'), bool):
        return {"error": "'uses_tcp' must be a boolean"}, 400
    if not isinstance(data.get('uses_layer_2'), bool):
        return {"error": "'uses_layer_2' must be a boolean"}, 400
    if not isinstance(data.get('uses_udp'), bool):
        return {"error": "'uses_udp' must be a boolean"}, 400
    if 'version' in data and not isinstance(data.get('version'), str):
        return {"error": "'version' must be a string"}, 400

    if data['uses_tcp'] and data['uses_layer_2']:
        return {"error": "'uses_layer_2' must be False if 'uses_tcp' is True"}, 400
    if data['uses_layer_2'] and 'ethernet_protocol_number' not in data:
        return {"error": "'ethernet_protocol_number' is required if 'uses_layer_2' is True"}, 400

    if data.get('ethernet_protocol_number') is not None and not isinstance(data.get('ethernet_protocol_number'), int):
        return {"error": "'ethernet_protocol_number' must be an integer"}, 400

    if 'short_description' in data and data.get('short_description') is not None and not isinstance(data.get('short_description'), str):
        return {"error": "'short description must be a string"}, 400
    if 'long_description' in data and data.get('long_description') is not None and not isinstance(data.get('long_description'), str):
        return {"error": "'long description must be a string"}, 400

    user_type_ids = data.get('user_type_ids', [])
    if not isinstance(user_type_ids, list):
        return {"error": "'user_type_ids' must be a list"}, 400
    if any(not isinstance(user_type_id, int) for user_type_id in user_type_ids):
        return {"error": "'user_type_ids' must be a list of integers"}, 400

    port_tuple_ids = data.get('port_tuple_ids', [])
    if not isinstance(port_tuple_ids, list):
        return {"error": "'port_tuple_ids' must be a list"}, 400
    if any(not isinstance(port_tuple_id, int) for port_tuple_id in port_tuple_ids):
        return {"error": "'port_tuple_ids' must be a list of integers"}, 400
    if len(port_tuple_ids) != len(set(port_tuple_ids)):
        return {"error": "'port_tuple_ids' must contain unique entries"}, 400

    return None, None

def validate_bitfield_data(data, required_fields=None):
    if required_fields is None:
        required_fields = ['bitfield_name', 'bitfield_size']
    missing_fields = required_missing_fields(data, required_fields)

    if missing_fields:
        return {"error": f"Missing required fields: {', '.join(missing_fields)}"}, 400

    if not isinstance(data['bitfield_name'], str):
        return {"error": "'bitfield_name' must be a string"}, 400

    if type(data['bitfield_size']) is not int or data['bitfield_size'] not in VALID_UINT_SIZES:
        return {"error": f"'bitfield_size' must be one of: {VALID_UINT_SIZES}"}, 400

    if 'bitfield_endianness' in data and data['bitfield_endianness'] not in VALID_ENDIANNESS:
        return {"error": "'bitfield_endianness' must be either 'big' or 'little'"}, 400

    if 'bitfield_reference' in data and not isinstance(data['bitfield_reference'], str):
        return {"error": "'bitfield_reference' must be a string"}, 400

    if 'bitfield_note' in data and not isinstance(data['bitfield_note'], str):
        return {"error": "'bitfield_note' must be a string"}, 400

    scope_error, scope_code = validate_optional_scope_id(data)
    if scope_error:
        return scope_error, scope_code

    return None, None

def validate_bitfield_field_data(data, required_fields=None):
    if required_fields is None:
        required_fields = ['field_name', 'field_type', 'starting_bit']

    for removed_field in ['bitfield_id', 'field_scope']:
        if removed_field in data:
            return {
                "error": f"'{removed_field}' is not supported on bitfield fields; associate fields from the parent bitfield"
            }, 400

    missing_fields = required_missing_fields(data, required_fields)
    if missing_fields:
        return {"error": f"Missing required fields: {', '.join(missing_fields)}"}, 400

    if not isinstance(data['field_name'], str):
        return {"error": "'field_name' must be a string"}, 400
    if not isinstance(data['field_type'], str):
        return {"error": "'field_type' must be a string"}, 400

    if data['field_type'] not in VALID_FIELD_TYPES:
        return {"error": f"'field_type' must be one of: {', '.join(VALID_FIELD_TYPES)}"}, 400

    if data['field_type'] == 'enum':
        ref_type = data.get('reference_type')
        if ref_type is None or (isinstance(ref_type, str) and not ref_type.strip()):
            return {"error": "'reference_type' is required when 'field_type' is 'enum'"}, 400

    for optional in ['field_description', 'field_note', 'reference_type']:
        if optional in data and data[optional] is not None and not isinstance(data[optional], str):
            return {"error": f"'{optional}' must be a string"}, 400

    if type(data['starting_bit']) is not int:
        return {"error": "'starting_bit' must be an integer"}, 400
    if data['starting_bit'] < 0:
        return {"error": "'starting_bit' must be greater than or equal to 0"}, 400
    if 'ending_bit' in data:
        if data['ending_bit'] is not None and type(data['ending_bit']) is not int:
            return {"error": "'ending_bit' must be an integer"}, 400
        if data.get('ending_bit') is not None and data['ending_bit'] < 0:
            return {"error": "'ending_bit' must be greater than or equal to 0"}, 400
        if data.get('ending_bit') is not None and data['starting_bit'] > data['ending_bit']:
            return {"error": "'starting_bit' cannot be greater than 'ending_bit'"}, 400

    if 'endianness' in data and data['endianness'] not in ['big', 'little', None]:
        return {"error": "'endianness' must be either 'big' or 'little'"}, 400

    return None, None

def validate_enum_data(data, required_fields=None):
    if required_fields is None:
        required_fields = ['name', 'size']

    missing_fields = required_missing_fields(data, required_fields)
    if missing_fields:
        return {"error": f"Missing required fields: {', '.join(missing_fields)}"}, 400

    if not isinstance(data.get('name'), str):
        return {"error": "'name' must be a string"}, 400

    if data.get('reference') is not None and not isinstance(data.get('reference'), str):
        return {"error": "'reference' must be a string if provided"}, 400

    if data.get('note') is not None and not isinstance(data.get('note'), str):
        return {"error": "'note' must be a string if provided"}, 400

    if data.get('size') is None or type(data.get('size')) is not int or data.get('size') < 1 or data.get('size') > 64:
        return {"error": "'size' must be an integer between 1 and 64"}, 400

    if 'endianness' in data and data.get('endianness') is not None:
        if data.get('endianness') not in VALID_ENDIANNESS:
            return {"error": "'endianness' must be either 'big' or 'little'"}, 400

    scope_error, scope_code = validate_optional_scope_id(data)
    if scope_error:
        return scope_error, scope_code

    return None, None

def validate_enum_value_data(data, required_fields=None):
    if required_fields is None:
        required_fields = ["field_value", "field_name", "log_value"]

    if 'enum_id' in data:
        return {
            "error": "'enum_id' is not supported on enum values; associate values from the parent enum"
        }, 400

    missing_fields = required_missing_fields(data, required_fields)

    if missing_fields:
        return {"error": f"Missing required fields: {', '.join(missing_fields)}"}, 400

    if not isinstance(data.get('field_name'), str):
        return {"error": "'field_name' must be a string"}, 400

    enum_value_number = coerce_enum_value_number(data.get('field_value'))
    if enum_value_number is None:
        return {"error": "'field_value' must be an integer"}, 400
    if enum_value_number < 0:
        return {"error": "'field_value' must be greater than or equal to 0"}, 400
    if enum_value_number > MAX_ENUM_VALUE:
        return {
            "error": (
                "'field_value' must fit within an unsigned 64-bit integer "
                f"(0 through {MAX_ENUM_VALUE})"
            )
        }, 400
    data['field_value'] = enum_value_number

    if not isinstance(data.get('log_value'), str):
        return {"error": "'log_value' must be a string"}, 400

    if 'field_note' in data and data.get('field_note') is not None and not isinstance(data.get('field_note'), str):
        return {"error": "'field_note' must be a string if provided"}, 400

    return None, None

def validate_object_field_data(data, is_update=False):
    # For updates, fields are optional; for creation, they're required
    if not is_update:
        required_fields = ["offset", "name", "type"]
        missing_fields = [field for field in required_fields if field not in data]

        if missing_fields:
            return {"error": f"Missing required fields: {', '.join(missing_fields)}"}, 400

    # Validate types if provided
    if 'offset' in data and not isinstance(data.get('offset'), int):
        return {"error": "'offset' must be an integer"}, 400
    if 'name' in data and not isinstance(data.get('name'), str):
        return {"error": "'name' must be a string"}, 400
    if 'type' in data and not isinstance(data.get('type'), str):
        return {"error": "'type' must be a string"}, 400

    # NOTE: we do NOT assert `type in VALID_FIELD_TYPES` here — user-declared
    # custom types (registered on the parser's Configuration) are referenced
    # by name through this same field. The preflight (il_preflight.py) resolves
    # custom vs built-in at export time with full parser context.

    if 'element_type' in data and data.get('element_type') is not None:
        if not isinstance(data['element_type'], str):
            return {"error": "'element_type' must be a string"}, 400
        if data['element_type'] not in VALID_FIELD_TYPES:
            return {"error": f"'element_type' must be one of: {', '.join(sorted(VALID_FIELD_TYPES))}"}, 400

    # Cross-field list↔element_type contract. Enforced on create; PATCH is
    # relaxed because partial updates can't see the post-merge state here.
    if not is_update:
        field_type = data.get('type')
        element_type = data.get('element_type')
        if field_type == 'list' and not element_type:
            return {"error": "'element_type' is required when 'type' is 'list'"}, 400
        if field_type and field_type != 'list' and element_type:
            return {"error": "'element_type' must only be set when 'type' is 'list'"}, 400

    if 'type' in data and data['type'] in ['enum', 'object', 'bitfield', 'switch']:
        if not data.get('reference_type'):
            return {"error": "'reference_type' is required when 'type' is one of ['enum', 'object', 'bitfield', 'switch']"}, 400

    if 'type' in data and data['type'] in ('uint', 'int') and 'size' in data and data['size'] is not None:
        if data['size'] not in VALID_UINT_SIZES:
            return {"error": f"'size' must be one of {VALID_UINT_SIZES} for uint/int types"}, 400

    if 'type' in data and data['type'] == 'addr' and 'size' in data and data['size'] is not None:
        if data['size'] not in VALID_ADDR_SIZES:
            return {"error": f"'size' must be one of {VALID_ADDR_SIZES} for addr type"}, 400

    if 'endianness' in data and data.get('endianness') is not None:
        if data.get('endianness') not in VALID_ENDIANNESS:
            return {"error": "'endianness' must be either 'big' or 'little'"}, 400

    return None, None


def validate_until_conditional_data(data, required_fields=None):
    if required_fields is None:
        required_fields = ["condition_type", "indicator"]

    missing_fields = required_missing_fields(data, required_fields)
    if missing_fields:
        return {"error": f"Missing required fields: {', '.join(missing_fields)}"}, 400

    if "condition_type" in data and not isinstance(data.get("condition_type"), str):
        return {"error": "'condition_type' must be a string"}, 400
    if "indicator" in data and not isinstance(data.get("indicator"), str):
        return {"error": "'indicator' must be a string"}, 400
    if "minus" in data and not isinstance(data.get("minus"), int):
        return {"error": "'minus' must be an integer"}, 400

    return None, None


def validate_conditional_field_data(data, required_fields=None):
    if required_fields is None:
        required_fields = ["conditional_and", "conditional_or"]

    missing_fields = required_missing_fields(data, required_fields)
    if missing_fields:
        return {"error": f"Missing required fields: {', '.join(missing_fields)}"}, 400

    if "conditional_and" in data and not isinstance(data.get("conditional_and"), bool):
        return {"error": "'conditional_and' must be a boolean"}, 400
    if "conditional_or" in data and not isinstance(data.get("conditional_or"), bool):
        return {"error": "'conditional_or' must be a boolean"}, 400

    if "conditional_tuple_ids" in data and not isinstance(data.get("conditional_tuple_ids"), list):
        return {"error": "'conditional_tuple_ids' must be a list"}, 400

    return None, None


def validate_conditional_tuple_data(data, is_update=False):
    if not is_update:
        required_fields = ["indicator", "operator", "value"]
        missing_fields = [field for field in required_fields if field not in data]
        if missing_fields:
            return {"error": f"Missing required fields: {', '.join(missing_fields)}"}, 400

    if "indicator" in data and not isinstance(data.get("indicator"), str):
        return {"error": "'indicator' must be a string"}, 400
    if "operator" in data and not isinstance(data.get("operator"), str):
        return {"error": "'operator' must be a string"}, 400
    if "value" in data and not isinstance(data.get("value"), (int, str)):
        return {"error": "'value' must be an integer or string"}, 400

    return None, None

def validate_usertype_data(data):
    required_fields = ["type_name", "function_name", "return_type"]
    missing_fields = required_missing_fields(data, required_fields)

    if missing_fields:
        return {"error": f"Missing required fields: {', '.join(missing_fields)}"}, 400

    if not isinstance(data.get('type_name'), str):
        return {"error": "'type_name' must be a string"}, 400

    if not isinstance(data.get('function_name'), str):
        return {"error": "'function_name' must be a string"}, 400

    if not isinstance(data.get('return_type'), str):
        return {"error": "'return_type' must be a string"}, 400

    return None, None

def validate_porttuple_data(data):
    required_fields = ["tcp_or_udp", "number"]
    missing_fields = required_missing_fields(data, required_fields)

    if missing_fields:
        return {"error": f"Missing required fields: {', '.join(missing_fields)}"}, 400

    if not isinstance(data.get('tcp_or_udp'), str):
        return {"error": "'tcp_or_udp' must be a string"}, 400

    if not isinstance(data.get('number'), int):
        return {"error": "'number' must be an integer"}, 400

    return None, None


def validate_switch_data(data, require_fields=False):
    if require_fields:
        required_fields = ["switch_name", "switch_option_ids"]
        missing = [field for field in required_fields if field not in data]
        if missing:
            return {"error": f"Missing required fields: {', '.join(missing)}"}, 400

    if "switch_name" in data and not isinstance(data.get("switch_name"), str):
        return {"error": "'switch_name' must be a string"}, 400

    if "switch_option_ids" in data:
        if not isinstance(data.get("switch_option_ids"), list):
            return {"error": "'switch_option_ids' must be a list"}, 400
        for opt_id in data.get("switch_option_ids"):
            if not isinstance(opt_id, int):
                return {"error": "'switch_option_ids' must be a list of integers"}, 400

    scope_error, scope_code = validate_optional_scope_id(data)
    if scope_error:
        return scope_error, scope_code

    return None, None


def validate_switch_option_data(data, require_fields=False):
    if require_fields:
        required_fields = ["switch_option_value", "action_id"]
        missing = required_missing_fields(data, required_fields)
        if missing:
            return {"error": f"Missing required fields: {', '.join(missing)}"}, 400

    if "switch_option_value" in data and not isinstance(data.get("switch_option_value"), str):
        return {"error": "'switch_option_value' must be a string"}, 400

    if "action_id" in data and not isinstance(data.get("action_id"), int):
        return {"error": "'action_id' must be an integer"}, 400

    return None, None


def validate_switch_action_data(data, require_fields=False):
    if require_fields:
        required_fields = ["switch_action_name", "switch_action_type"]
        missing = [field for field in required_fields if field not in data]
        if missing:
            return {"error": f"Missing required fields: {', '.join(missing)}"}, 400

    for field in ["switch_action_name", "switch_action_type"]:
        if field in data and not isinstance(data.get(field), str):
            return {"error": f"'{field}' must be a string"}, 400

    for field in [
        "switch_action_reference_type",
        "switch_action_scope",
        "switch_action_element_type",
    ]:
        if field in data and data.get(field) is not None and not isinstance(data.get(field), str):
            return {"error": f"'{field}' must be a string"}, 400

    if "switch_action_size" in data and data.get("switch_action_size") is not None:
        if not isinstance(data.get("switch_action_size"), int):
            return {"error": "'switch_action_size' must be an integer"}, 400
        action_type = data.get("switch_action_type")
        if action_type in ('uint', 'int') and data["switch_action_size"] not in VALID_UINT_SIZES:
            return {"error": f"'switch_action_size' must be one of {VALID_UINT_SIZES} for uint/int types"}, 400
        if action_type == 'addr' and data["switch_action_size"] not in VALID_ADDR_SIZES:
            return {"error": f"'switch_action_size' must be one of {VALID_ADDR_SIZES} for addr type"}, 400

    for until_field in ["switch_action_until_condition_type", "switch_action_until_indicator"]:
        if until_field in data and data.get(until_field) is not None and not isinstance(data.get(until_field), str):
            return {"error": f"'{until_field}' must be a string"}, 400

    if "switch_action_until_minus" in data and data.get("switch_action_until_minus") is not None:
        if not isinstance(data.get("switch_action_until_minus"), int):
            return {"error": "'switch_action_until_minus' must be an integer"}, 400

    # Complex and list actions require a reference target; void/primitive actions do not.
    action_type = data.get("switch_action_type")
    if action_type in COMPLEX_TYPES or action_type == "switch":
        if not data.get("switch_action_reference_type"):
            return {"error": "'switch_action_reference_type' is required when 'switch_action_type' is enum/object/bitfield/switch"}, 400
    if action_type == "list":
        if not data.get("switch_action_element_type"):
            return {"error": "'switch_action_element_type' is required when 'switch_action_type' is list"}, 400

    return None, None


def validate_dependency_data(data, require_fields=False):
    if 'reference_scope' in data and 'scope' not in data:
        data['scope'] = data.get('reference_scope')

    if require_fields:
        required_fields = ["name", "type"]
        missing = [field for field in required_fields if field not in data]
        if missing:
            return {"error": f"Missing required fields: {', '.join(missing)}"}, 400

    if "name" in data and not isinstance(data.get("name"), str):
        return {"error": "'name' must be a string"}, 400
    if "type" in data and not isinstance(data.get("type"), str):
        return {"error": "'type' must be a string"}, 400

    # Unlike object-field / switch-action types, dependency types do not support
    # user-declared custom types — dependencies pass raw wire values through to
    # child parsers, so only built-in keywords are meaningful here.
    if "type" in data and data["type"] not in VALID_FIELD_TYPES:
        return {"error": f"'type' must be one of: {', '.join(sorted(VALID_FIELD_TYPES))}"}, 400

    if "size" in data and data.get("size") is not None:
        if not isinstance(data.get("size"), int):
            return {"error": "'size' must be an integer"}, 400
        if data.get("type") in ["uint", "int"] and data.get("size") not in VALID_UINT_SIZES:
            return {"error": f"'size' must be one of {VALID_UINT_SIZES} for uint/int types"}, 400
        if data.get("type") == "addr" and data.get("size") not in VALID_ADDR_SIZES:
            return {"error": f"'size' must be one of {VALID_ADDR_SIZES} for addr type"}, 400

    if "reference_type" in data and data.get("reference_type") is not None:
        if not isinstance(data.get("reference_type"), str):
            return {"error": "'reference_type' must be a string"}, 400

    if "scope" in data and data.get("scope") is not None:
        if not isinstance(data.get("scope"), str):
            return {"error": "'scope' must be a string"}, 400

    complex_types = set(COMPLEX_TYPES) | {"switch"}
    if data.get("type") in complex_types:
        if not data.get("reference_type"):
            return {"error": "'reference_type' is required when 'type' is enum/object/bitfield/switch"}, 400
        if not data.get("scope"):
            return {"error": "'scope' is required when 'type' is enum/object/bitfield/switch"}, 400

    if "endianness" in data and data.get("endianness") is not None:
        if data.get("endianness") not in VALID_ENDIANNESS:
            return {"error": "'endianness' must be either 'big' or 'little'"}, 400

    return None, None
