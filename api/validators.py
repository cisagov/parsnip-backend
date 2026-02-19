from models import VALID_FIELD_TYPES, VALID_UINT_SIZES, VALID_ENDIANNESS, COMPLEX_TYPES

def validate_configuration_data(data):
    if 'uses_tcp' in data and 'uses_tcp_ip' not in data:
        data['uses_tcp_ip'] = data.get('uses_tcp')

    required_fields = ['parser_name', 'entry_point', 'uses_tcp_ip', 'uses_layer_2']
    missing_fields = [field for field in required_fields if field not in data]

    if missing_fields:
        return {"error": f"Missing required fields: {', '.join(missing_fields)}"}, 400

    if not isinstance(data.get('parser_name'), str):
        return {"error": "'parser_name' must be a string"}, 400
    if not isinstance(data.get('entry_point'), str):
        return {"error": "'entry_point' must be a string"}, 400
    if not isinstance(data.get('uses_tcp_ip'), bool):
        return {"error": "'uses_tcp_ip' must be a boolean"}, 400
    if not isinstance(data.get('uses_layer_2'), bool):
        return {"error": "'uses_layer_2' must be a boolean"}, 400
    if data['uses_tcp_ip'] and data['uses_layer_2']:
        return {"error": "'uses_layer_2' must be False if 'uses_tcp_ip' is True"}, 400
    if data['uses_layer_2'] and 'ethernet_protocol_number' not in data:
        return {"error": "'ethernet_protocol_number' is required if 'uses_layer_2' is True"}, 400
    if data['uses_tcp_ip'] and data.get('port_tuples'):
        # Convert port_tuples to a hashable format for duplicate checking
        port_tuple_set = set((pt.get('protocol'), pt.get('port')) for pt in data['port_tuples'])
        if len(port_tuple_set) != len(data['port_tuples']):
            return {"error": "'port_tuples' must contain unique entries"}, 400
    if data.get('ethernet_protocol_number') and not isinstance(data.get('ethernet_protocol_number'), int):
        return {"error": "'ethernet_protocol_number' must be an integer"}, 400
    if data.get('port_tuples') and not isinstance(data.get('port_tuples'), list):
        return {"error": "'port_tuples' must be a list"}, 400
    if data.get('scope') and not isinstance(data.get('scope'), list):
        return {"error": "'scope' must be a list of strings"}, 400
    if data.get('short_description') and not isinstance(data.get('short_description'), str):
        return {"error": "'short description must be a string"}, 400
    if data.get('long_description') and not isinstance(data.get('long_description'), str):
        return {"error": "'long description must be a string"}, 400
    if not isinstance(data.get('uses_udp'), bool):
        return {"error": "'uses_udp must be a boolean"}, 400

    # Default scope if not provided
    if 'scope' not in data:
        data['scope'] = ["general"]

    # Validate user_types structure
    user_types = data.get('user_types', [])
    if not isinstance(user_types, list):
        return {"error": "'user_types' must be a list"}, 400

    if user_types and isinstance(user_types[0], dict):
        valid_types = {"uint", "int", "float", "bytes", "void", "bool"}
        for ut in user_types:
            if not all(k in ut for k in ("type_name", "interpretation_function_name", "function_return_type")):
                return {"error": "Each user_type must include 'type_name', 'interpretation_function_name', and 'function_return_type'"}, 400
            if ut["function_return_type"] not in valid_types:
                return {"error": f"Invalid function return type: {ut['function_return_type']}"}, 400

    port_tuples = data.get('port_tuples', [])
    if not isinstance(port_tuples, list):
        return {"error": "'port_tuples' must be a list"}, 400

    if port_tuples and isinstance(port_tuples[0], dict):
        for ut in port_tuples:
            if not all(k in ut for k in ("protocol", "port")):
                return {"error": "Each port_tuple must include 'protocol' and 'port'"}, 400

    return None, None

def validate_bitfield_data(data):
    required_fields = ['bitfield_name', 'bitfield_size']
    missing_fields = [field for field in required_fields if field not in data]

    if missing_fields:
        return {"error": f"Missing required fields: {', '.join(missing_fields)}"}, 400

    if not isinstance(data['bitfield_name'], str):
        return {"error": "'bitfield_name' must be a string"}, 400

    if not isinstance(data['bitfield_size'], int) or data['bitfield_size'] not in VALID_UINT_SIZES:
        return {"error": f"'bitfield_size' must be one of: {VALID_UINT_SIZES}"}, 400

    if 'endianness' in data and data['endianness'] not in VALID_ENDIANNESS:
        return {"error": "'endianness' must be either 'big' or 'little'"}, 400

    if 'bitfield_reference' in data and not isinstance(data['bitfield_reference'], str):
        return {"error": "'bitfield_reference' must be a string"}, 400

    if 'bitfield_note' in data and not isinstance(data['bitfield_note'], str):
        return {"error": "'bitfield_note' must be a string"}, 400

    return None, None

def validate_bitfield_field_data(data):
    required_fields = ['field_name', 'field_type']
    if 'bit_range' not in data and 'starting_bit' not in data:
        return {"error": "Either 'bit_range' or 'starting_bit' is required"}, 400

    missing_fields = [field for field in required_fields if field not in data]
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

    for optional in ['field_description', 'field_note', 'field_scope', 'reference_type']:
        if optional in data and data[optional] is not None and not isinstance(data[optional], str):
            return {"error": f"'{optional}' must be a string"}, 400

    if 'bit_range' in data:
        if not isinstance(data['bit_range'], str):
            return {"error": "'bit_range' must be a string in the format 'x' or 'x..y'"}, 400
        try:
            if '..' in data['bit_range']:
                start, end = map(int, data['bit_range'].split('..'))
                if start > end:
                    return {"error": "'bit_range' start cannot be greater than end"}, 400
            else:
                int(data['bit_range'])
        except ValueError:
            return {"error": "'bit_range' must contain valid integers"}, 400
    else:
        if not isinstance(data['starting_bit'], int):
            return {"error": "'starting_bit' must be an integer"}, 400
        if 'ending_bit' in data:
            if data['ending_bit'] is not None and not isinstance(data['ending_bit'], int):
                return {"error": "'ending_bit' must be an integer"}, 400
            if data.get('ending_bit') is not None and data['starting_bit'] > data['ending_bit']:
                return {"error": "'starting_bit' cannot be greater than 'ending_bit'"}, 400

    if 'endianness' in data and data['endianness'] not in ['big', 'little', None]:
        return {"error": "'endianness' must be either 'big' or 'little'"}, 400

    return None, None

def validate_enum_data(data):
    if not isinstance(data.get('name'), str):
        return {"error": "'name' must be a string"}, 400

    if data.get('reference') is not None and not isinstance(data.get('reference'), str):
        return {"error": "'reference' must be a string if provided"}, 400

    if data.get('note') is not None and not isinstance(data.get('note'), str):
        return {"error": "'note' must be a string if provided"}, 400

    if data.get('size') is None or not isinstance(data.get('size'), int) or data.get('size') < 0:
        return {"error": "'size' must be a non-negative integer"}, 400

    if data.get('size') not in [8, 16, 32, 64]:
        return {"error": "'size' must be one of the following values: 8, 16, 32, 64"}, 400

    if 'endianness' in data and data.get('endianness') is not None:
        if data.get('endianness') not in VALID_ENDIANNESS:
            return {"error": "'endianness' must be either 'big' or 'little'"}, 400

    return None, None

def validate_enum_value_data(data):
    required_fields = ["field_value", "field_name", "log_value"]
    missing_fields = [field for field in required_fields if field not in data]

    if missing_fields:
        return {"error": f"Missing required fields: {', '.join(missing_fields)}"}, 400

    if not isinstance(data.get('field_name'), str):
        return {"error": "'field_name' must be a string"}, 400

    if not isinstance(data.get('field_value'), str):
        return {"error": "'field_value' must be a string"}, 400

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
    if 'type' in data and data['type'] not in VALID_FIELD_TYPES:
        return {"error": f"'type' must be one of {', '.join(VALID_FIELD_TYPES)}"}, 400

    if 'type' in data and data['type'] in ['enum', 'object', 'bitfield', 'switch']:
        if not data.get('reference_type'):
            return {"error": "'reference_type' is required when 'type' is one of ['enum', 'object', 'bitfield', 'switch']"}, 400

    if 'endianness' in data and data.get('endianness') is not None:
        if data.get('endianness') not in VALID_ENDIANNESS:
            return {"error": "'endianness' must be either 'big' or 'little'"}, 400

    return None, None

def validate_object_dependency_data(data):
    if 'scope' in data and 'reference_scope' not in data:
        data['reference_scope'] = data.get('scope')

    required_fields = ["name", "type"]
    missing_fields = [field for field in required_fields if field not in data]

    if missing_fields:
        return {"error": f"Missing required fields: {', '.join(missing_fields)}"}, 400

    if not isinstance(data["name"], str):
        return {"error": "'name' must be a string"}, 400
    if not isinstance(data["type"], str):
        return {"error": "'type' must be a string"}, 400

    if "size" in data and not isinstance(data["size"], int):
        return {"error": "'size' must be an integer if provided"}, 400
    if "reference_type" in data and not isinstance(data["reference_type"], str):
        return {"error": "'reference_type' must be a string if provided"}, 400
    if "reference_scope" in data and not isinstance(data["reference_scope"], str):
        return {"error": "'reference_scope' must be a string if provided"}, 400

    if data['type'] in COMPLEX_TYPES:
        if 'reference_type' not in data or not isinstance(data['reference_type'], str):
            return {"error": "'reference_type' is required when 'type' is enum/object/bitfield"}, 400
        if 'reference_scope' not in data or not isinstance(data['reference_scope'], str):
            return {"error": "'reference_scope' is required when 'reference_type' is provided"}, 400

    return None, None


def validate_until_conditional_data(data, is_update=False):
    if not is_update:
        required_fields = ["condition_type", "indicator", "minus"]
        missing_fields = [field for field in required_fields if field not in data]
        if missing_fields:
            return {"error": f"Missing required fields: {', '.join(missing_fields)}"}, 400

    if "condition_type" in data and not isinstance(data.get("condition_type"), str):
        return {"error": "'condition_type' must be a string"}, 400
    if "indicator" in data and not isinstance(data.get("indicator"), str):
        return {"error": "'indicator' must be a string"}, 400
    if "minus" in data and not isinstance(data.get("minus"), int):
        return {"error": "'minus' must be an integer"}, 400

    return None, None


def validate_conditional_field_data(data, is_update=False):
    if not is_update:
        required_fields = ["conditional_and", "conditional_or"]
        missing_fields = [field for field in required_fields if field not in data]
        if missing_fields:
            return {"error": f"Missing required fields: {', '.join(missing_fields)}"}, 400

    if "conditional_and" in data and not isinstance(data.get("conditional_and"), bool):
        return {"error": "'conditional_and' must be a boolean"}, 400
    if "conditional_or" in data and not isinstance(data.get("conditional_or"), bool):
        return {"error": "'conditional_or' must be a boolean"}, 400

    if "conditional_tuples" in data and not isinstance(data.get("conditional_tuples"), list):
        return {"error": "'conditional_tuples' must be a list"}, 400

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
    if "value" in data and not isinstance(data.get("value"), int):
        return {"error": "'value' must be an integer"}, 400

    return None, None

def validate_usertype_data(data):
    required_fields = ["type_name"]
    missing_fields = [field for field in required_fields if field not in data]

    if missing_fields:
        return {"error": f"Missing required fields: {', '.join(missing_fields)}"}, 400

    if 'function_name' in data and 'func_name' not in data:
        data['func_name'] = data.get('function_name')

    if not isinstance(data.get('type_name'), str):
        return {"error": "'type_name' must be a string"}, 400

    if data.get('func_name') and not isinstance(data.get('func_name'), str):
        return {"error": "'func_name' must be a string if provided"}, 400

    if data.get('return_type') and not isinstance(data.get('return_type'), str):
        return {"error": "'return_type' must be a string if provided"}, 400

    return None, None

def validate_porttuple_data(data):
    if 'tcp_or_udp' in data and 'protocol' not in data:
        data['protocol'] = data.get('tcp_or_udp')
    if 'number' in data and 'port' not in data:
        data['port'] = data.get('number')

    required_fields = ["protocol", "port"]
    missing_fields = [field for field in required_fields if field not in data]

    if missing_fields:
        return {"error": f"Missing required fields: {', '.join(missing_fields)}"}, 400

    if not isinstance(data.get('protocol'), str):
        return {"error": "'protocol' must be a string"}, 400

    if not isinstance(data.get('port'), int):
        return {"error": "'port' must be an integer"}, 400

    return None, None

def validate_switch_dependency_data(data):
    required_fields = ["name", "type"]
    missing_fields = [field for field in required_fields if field not in data]

    if missing_fields:
        return {"error": f"Missing required fields: {', '.join(missing_fields)}"}, 400

    if not isinstance(data.get('name'), str):
        return {"error": "'name' must be a string"}, 400

    if not isinstance(data.get('type'), str):
        return {"error": "'type' must be a string"}, 400

    # Validate type is valid
    if data['type'] not in VALID_FIELD_TYPES and data['type'] not in COMPLEX_TYPES:
        return {"error": f"'type' must be one of {VALID_FIELD_TYPES + COMPLEX_TYPES}"}, 400

    # If type requires size, validate it
    if data['type'] in ['uint', 'int'] and 'size' in data:
        if data['size'] not in VALID_UINT_SIZES:
            return {"error": f"'size' must be one of {VALID_UINT_SIZES}"}, 400

    return None, None


def validate_switch_data(data, require_fields=False):
    if require_fields:
        required_fields = ["name", "switch_options"]
        missing = [field for field in required_fields if field not in data]
        if missing:
            return {"error": f"Missing required fields: {', '.join(missing)}"}, 400

    if "name" in data and not isinstance(data.get("name"), str):
        return {"error": "'name' must be a string"}, 400

    if "switch_options" in data:
        if not isinstance(data.get("switch_options"), list):
            return {"error": "'switch_options' must be a list"}, 400
        for opt_id in data.get("switch_options"):
            if not isinstance(opt_id, int):
                return {"error": "'switch_options' must be a list of integers"}, 400

    return None, None


def validate_switch_option_data(data, require_fields=False):
    if "action_id" in data and "action" not in data:
        data["action"] = data.get("action_id")

    if require_fields:
        required_fields = ["value", "action"]
        missing = [field for field in required_fields if field not in data]
        if missing:
            return {"error": f"Missing required fields: {', '.join(missing)}"}, 400

    if "value" in data and not isinstance(data.get("value"), str):
        return {"error": "'value' must be a string"}, 400

    if "action" in data and not isinstance(data.get("action"), int):
        return {"error": "'action' must be an integer"}, 400

    return None, None


def validate_switch_action_data(data, require_fields=False):
    if require_fields:
        required_fields = ["action_name", "action_type", "reference_type", "scope"]
        missing = [field for field in required_fields if field not in data]
        if missing:
            return {"error": f"Missing required fields: {', '.join(missing)}"}, 400

    for field in ["action_name", "action_type", "reference_type", "scope"]:
        if field in data and not isinstance(data.get(field), str):
            return {"error": f"'{field}' must be a string"}, 400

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

    if "size" in data and data.get("size") is not None:
        if not isinstance(data.get("size"), int):
            return {"error": "'size' must be an integer"}, 400
        if data.get("type") in ["uint", "int"] and data.get("size") not in VALID_UINT_SIZES:
            return {"error": f"'size' must be one of {VALID_UINT_SIZES}"}, 400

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
