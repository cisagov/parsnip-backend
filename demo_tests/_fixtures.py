from typing import Tuple

from ._client import DemoClient
from ._utils import unique_name


def create_parser(client: DemoClient, parser_name: str | None = None) -> Tuple[str, int]:
    name = parser_name or unique_name("Parser")
    payload = {"parser_name": name}
    result = client.post_json("/parsers", payload, expected=201)
    return name, result["parser_id"]


def delete_parser(client: DemoClient, parser_id: int) -> None:
    client.delete(f"/parsers/{parser_id}", expected=204)


def create_parser_configuration(client: DemoClient, parser_id: int) -> int:
    payload = {
        "entry_point": "parse_demo",
        "uses_tcp": True,
        "uses_layer_2": False,
        "uses_udp": False,
        "version": "1.0.0",
        "short_description": "Demo config",
        "long_description": "Demo configuration",
    }
    result = client.post_json(f"/parsers/{parser_id}/configuration", payload, expected=201)
    return result["configuration_id"]


def delete_parser_configuration(client: DemoClient, parser_id: int) -> None:
    client.delete(f"/parsers/{parser_id}/configuration", expected=204)


def create_parser_with_configuration(client: DemoClient) -> Tuple[str, int, int]:
    parser_name, parser_id = create_parser(client)
    configuration_id = create_parser_configuration(client, parser_id)
    return parser_name, parser_id, configuration_id


_general_scope_cache: dict[str, int] = {}


def ensure_general_scope(client: DemoClient) -> int:
    base_url = client.base_url
    cached_id = _general_scope_cache.get(base_url)
    if cached_id is not None:
        return cached_id

    scopes_payload = client.get_json("/scopes")
    scopes = scopes_payload["scopes"] if isinstance(scopes_payload, dict) else scopes_payload
    for scope in scopes:
        if str(scope.get("name", "")).lower() == "general":
            scope_id = scope["scope_id"]
            _general_scope_cache[base_url] = scope_id
            return scope_id

    result = client.post_json("/scopes", {"name": "general"}, expected=201)
    scope_id = result["scope_id"]
    _general_scope_cache[base_url] = scope_id
    return scope_id


def create_enum_payload(scope_id: int | None = None) -> dict:
    payload = {
        "enum_name": unique_name("Enum"),
        "enum_reference": "Demo reference",
        "enum_notes": "Demo notes",
        "enum_size": 8,
        "enum_endianness": "little",
    }
    if scope_id is not None:
        payload["scope_id"] = scope_id
    return payload


def create_enum(client: DemoClient) -> Tuple[int, dict]:
    scope_id = ensure_general_scope(client)
    payload = create_enum_payload(scope_id)
    result = client.post_json("/enums", payload, expected=201)
    return result["enum_id"], payload


def create_parser_enum(client: DemoClient, parser_id: int) -> Tuple[int, dict]:
    scope_id = ensure_general_scope(client)
    payload = create_enum_payload(scope_id)
    result = client.post_json(f"/parsers/{parser_id}/enums", payload, expected=201)
    return result["enum_id"], payload


def delete_enum(client: DemoClient, enum_id: int) -> None:
    client.delete(f"/enums/{enum_id}", expected=200)


def create_enum_value_payload(value: int = 1) -> dict:
    return {
        "enum_value_name": unique_name("EnumValue"),
        "enum_value": value,
        "enum_log_value": "ENUM_ONE",
        "enum_value_note": "Demo enum value",
    }


def create_enum_value(client: DemoClient, enum_id: int | None = None, value: int = 1) -> Tuple[int, dict]:
    payload = create_enum_value_payload(value)
    if enum_id is not None:
        result = client.post_json(f"/enums/{enum_id}/enum_values", payload, expected=201)
    else:
        result = client.post_json("/enum_values", payload, expected=201)
    return result["enum_value_id"], payload


def delete_enum_value(client: DemoClient, value_id: int) -> None:
    client.delete(f"/enum_values/{value_id}", expected=200)


def create_bitfield_payload(scope_id: int | None = None) -> dict:
    payload = {
        "bitfield_name": unique_name("Bitfield"),
        "bitfield_reference": "Demo bitfield",
        "bitfield_note": "Demo note",
        "bitfield_size": 32,
        "bitfield_endianness": "little",
    }
    if scope_id is not None:
        payload["scope_id"] = scope_id
    return payload


def create_bitfield(client: DemoClient) -> Tuple[int, dict]:
    scope_id = ensure_general_scope(client)
    payload = create_bitfield_payload(scope_id)
    result = client.post_json("/bitfields", payload, expected=201)
    return result["bitfield_id"], payload


def create_parser_bitfield(client: DemoClient, parser_id: int) -> Tuple[int, dict]:
    scope_id = ensure_general_scope(client)
    payload = create_bitfield_payload(scope_id)
    result = client.post_json(f"/parsers/{parser_id}/bitfields", payload, expected=201)
    return result["bitfield_id"], payload


def delete_bitfield(client: DemoClient, bitfield_id: int) -> None:
    client.delete(f"/bitfields/{bitfield_id}", expected=200)


def create_bitfield_field_payload() -> dict:
    return {
        "bitfield_field_name": unique_name("BitfieldField"),
        "bitfield_field_description": "Demo bitfield field",
        "bitfield_field_note": "Demo bitfield field note",
        "bitfield_field_type": "uint",
        "bitfield_field_reference_type": "uint",
        "bitfield_field_starting_bit": 0,
        "bitfield_field_ending_bit": 0,
    }


def create_bitfield_field(client: DemoClient, bitfield_id: int | None = None) -> Tuple[int, dict]:
    payload = create_bitfield_field_payload()
    if bitfield_id is not None:
        result = client.post_json(f"/bitfields/{bitfield_id}/bitfield_fields", payload, expected=201)
    else:
        result = client.post_json("/bitfield_fields", payload, expected=201)
    return result["bitfield_field_id"], payload


def delete_bitfield_field(client: DemoClient, field_id: int) -> None:
    client.delete(f"/bitfield_fields/{field_id}", expected=200)


def create_object_payload(scope_id: int | None = None) -> dict:
    payload = {
        "object_name": unique_name("Object"),
        "object_reference": "Demo object",
        "object_note": "Demo note",
        "log_independently": True,
        "log_with_parent": False,
    }
    if scope_id is not None:
        payload["scope_id"] = scope_id
    return payload


def create_object(client: DemoClient) -> Tuple[int, dict]:
    scope_id = ensure_general_scope(client)
    payload = create_object_payload(scope_id)
    result = client.post_json("/objects", payload, expected=201)
    return result["object_id"], payload


def create_parser_object(client: DemoClient, parser_id: int) -> Tuple[int, dict]:
    scope_id = ensure_general_scope(client)
    payload = create_object_payload(scope_id)
    result = client.post_json(f"/parsers/{parser_id}/objects", payload, expected=201)
    return result["object_id"], payload


def delete_object(client: DemoClient, object_id: int) -> None:
    client.delete(f"/objects/{object_id}", expected=200)


def create_object_field_payload() -> dict:
    return {
        "object_field_offset": 0,
        "object_field_name": unique_name("Field"),
        "object_field_type": "uint",
        "object_field_size": 8,
    }


def create_object_field(client: DemoClient, object_id: int | None = None) -> Tuple[int, dict]:
    payload = create_object_field_payload()
    if object_id is not None:
        result = client.post_json(f"/objects/{object_id}/object_fields", payload, expected=201)
    else:
        result = client.post_json("/object_fields", payload, expected=201)
    return result["object_field_id"], payload


def delete_object_field(client: DemoClient, field_id: int) -> None:
    client.delete(f"/object_fields/{field_id}", expected=200)


def create_input_payload() -> dict:
    return {
        "source": "field",
        "is_additional": False,
    }


def create_input(client: DemoClient, field_id: int | None = None) -> Tuple[int, dict]:
    payload = create_input_payload()
    if field_id is not None:
        result = client.post_json(f"/object_fields/{field_id}/inputs", payload, expected=201)
    else:
        result = client.post_json("/inputs", payload, expected=201)
    return result["input_id"], payload


def delete_input(client: DemoClient, input_id: int) -> None:
    client.delete(f"/inputs/{input_id}", expected=200)


def create_until_conditional_payload() -> dict:
    return {
        "condition_type": "size",
        "indicator": "length",
        "minus": 1,
    }


def create_until_conditional(client: DemoClient, field_id: int | None = None) -> Tuple[int, dict]:
    payload = create_until_conditional_payload()
    if field_id is not None:
        result = client.post_json(f"/object_fields/{field_id}/until_conditionals", payload, expected=201)
    else:
        result = client.post_json("/until_conditionals", payload, expected=201)
    return result["until_conditional_id"], payload


def delete_until_conditional(client: DemoClient, until_id: int) -> None:
    client.delete(f"/until_conditionals/{until_id}", expected=200)


def create_conditional_tuple_payload() -> dict:
    return {
        "indicator": "flag",
        "operator": "==",
        "value": 1,
    }


def create_conditional_tuple(client: DemoClient, conditional_field_id: int | None = None) -> Tuple[int, dict]:
    payload = create_conditional_tuple_payload()
    if conditional_field_id is not None:
        result = client.post_json(
            f"/conditional_fields/{conditional_field_id}/conditional_tuples",
            payload,
            expected=201,
        )
    else:
        result = client.post_json("/conditional_tuples", payload, expected=201)
    return result["conditional_tuple_id"], payload


def delete_conditional_tuple(client: DemoClient, tuple_id: int) -> None:
    client.delete(f"/conditional_tuples/{tuple_id}", expected=200)


def create_conditional_field_payload(tuple_ids: list[int] | None = None) -> dict:
    return {
        "conditional_and": True,
        "conditional_or": False,
        "conditional_tuple_ids": tuple_ids or [],
    }


def create_conditional_field(client: DemoClient, field_id: int | None = None, tuple_ids: list[int] | None = None) -> Tuple[int, dict]:
    payload = create_conditional_field_payload(tuple_ids)
    if field_id is not None:
        result = client.post_json(f"/object_fields/{field_id}/conditional_fields", payload, expected=201)
    else:
        result = client.post_json("/conditional_fields", payload, expected=201)
    return result["conditional_field_id"], payload


def delete_conditional_field(client: DemoClient, conditional_field_id: int) -> None:
    client.delete(f"/conditional_fields/{conditional_field_id}", expected=200)


def create_switch_payload(option_ids: list[int] | None = None, scope_id: int | None = None) -> dict:
    payload = {
        "switch_name": unique_name("Switch"),
        "switch_option_ids": option_ids or [],
    }
    if scope_id is not None:
        payload["scope_id"] = scope_id
    return payload


def create_switch(client: DemoClient, option_ids: list[int] | None = None) -> Tuple[int, dict]:
    scope_id = ensure_general_scope(client)
    payload = create_switch_payload(option_ids, scope_id)
    result = client.post_json("/switches", payload, expected=201)
    return result["switch_id"], payload

def create_parser_switch(client: DemoClient, parser_id: int, option_ids: list[int] | None = None) -> Tuple[int, dict]:
    scope_id = ensure_general_scope(client)
    payload = create_switch_payload(option_ids, scope_id)
    result = client.post_json(f"/parsers/{parser_id}/switches", payload, expected=201)
    return result["switch_id"], payload


def delete_switch(client: DemoClient, switch_id: int) -> None:
    client.delete(f"/switches/{switch_id}", expected=200)


def create_switch_action_payload() -> dict:
    return {
        "switch_action_name": unique_name("SwitchAction"),
        "switch_action_type": "uint",
        "switch_action_reference_type": "uint",
        "switch_action_scope": "general",
    }


def create_switch_action(client: DemoClient) -> Tuple[int, dict]:
    payload = create_switch_action_payload()
    result = client.post_json("/switch_actions", payload, expected=201)
    return result["switch_action_id"], payload


def delete_switch_action(client: DemoClient, action_id: int) -> None:
    client.delete(f"/switch_actions/{action_id}", expected=200)


def create_switch_option_payload(action_id: int) -> dict:
    return {
        "switch_option_value": "1",
        "action_id": action_id,
    }


def create_switch_option(client: DemoClient, action_id: int) -> Tuple[int, dict]:
    payload = create_switch_option_payload(action_id)
    result = client.post_json("/switch_options", payload, expected=201)
    return result["switch_option_id"], payload


def delete_switch_option(client: DemoClient, option_id: int) -> None:
    client.delete(f"/switch_options/{option_id}", expected=200)


def create_dependency_payload() -> dict:
    return {
        "name": unique_name("Dependency"),
        "type": "uint",
        "size": 8,
        "reference_type": "uint",
        "scope": "general",
        "description": "Demo dependency",
        "notes": "Demo notes",
        "endianness": "little",
    }


def create_dependency(client: DemoClient) -> Tuple[int, dict]:
    payload = create_dependency_payload()
    result = client.post_json("/dependencies", payload, expected=201)
    return result["dependency_id"], payload


def delete_dependency(client: DemoClient, dependency_id: int) -> None:
    client.delete(f"/dependencies/{dependency_id}", expected=200)


def create_port_tuple(client: DemoClient) -> Tuple[int, dict]:
    payload = {"tcp_or_udp": "tcp", "number": 443}
    result = client.post_json("/port_tuples", payload, expected=201)
    return result["port_tuple_id"], payload


def delete_port_tuple(client: DemoClient, port_tuple_id: int) -> None:
    client.delete(f"/port_tuples/{port_tuple_id}", expected=200)


def create_scope(client: DemoClient) -> Tuple[int, dict]:
    payload = {"name": unique_name("Scope")}
    result = client.post_json("/scopes", payload, expected=201)
    return result["scope_id"], payload


def delete_scope(client: DemoClient, scope_id: int) -> None:
    client.delete(f"/scopes/{scope_id}", expected=200)


def create_user_type(client: DemoClient) -> Tuple[int, dict]:
    payload = {"type_name": unique_name("UserType"), "function_name": "fn", "return_type": "uint"}
    result = client.post_json("/user_types", payload, expected=201)
    return result["user_type_id"], payload


def delete_user_type(client: DemoClient, user_type_id: int) -> None:
    client.delete(f"/user_types/{user_type_id}", expected=200)


def create_copyright(client: DemoClient) -> Tuple[int, dict]:
    payload = {
        "copyright_holder_name": "Demo Holder",
        "copyright_contact_email": "demo@example.com",
        "license": "MIT",
    }
    result = client.post_json("/copyright_entries", payload, expected=201)
    return result["copyright_id"], payload


def delete_copyright(client: DemoClient, copyright_id: int) -> None:
    client.delete(f"/copyright_entries/{copyright_id}", expected=200)


def create_configuration_port_tuple(client: DemoClient, configuration_id: int) -> Tuple[int, dict]:
    payload = {"tcp_or_udp": "tcp", "number": 80}
    result = client.post_json(f"/configurations/{configuration_id}/port_tuples", payload, expected=201)
    return result["port_tuple_id"], payload


def create_configuration_scope(client: DemoClient, configuration_id: int) -> Tuple[int, dict]:
    payload = {"name": unique_name("ConfigScope")}
    result = client.post_json(f"/configurations/{configuration_id}/scopes", payload, expected=201)
    return result["scope_id"], payload


def create_configuration_user_type(client: DemoClient, configuration_id: int) -> Tuple[int, dict]:
    payload = {"type_name": unique_name("ConfigUserType"), "function_name": "fn", "return_type": "uint"}
    result = client.post_json(f"/configurations/{configuration_id}/user_types", payload, expected=201)
    return result["user_type_id"], payload


def create_configuration_copyright(client: DemoClient, configuration_id: int) -> Tuple[int, dict]:
    payload = {
        "copyright_holder_name": "Config Holder",
        "copyright_contact_email": "config@example.com",
        "license": "MIT",
    }
    result = client.post_json(f"/configurations/{configuration_id}/copyright_entries", payload, expected=201)
    return result["copyright_id"], payload
