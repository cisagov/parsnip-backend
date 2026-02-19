from typing import Tuple

from ._client import DemoClient
from ._utils import unique_name


def create_parser(client: DemoClient, parser_name: str | None = None) -> Tuple[str, int]:
    name = parser_name or unique_name("Parser")
    payload = {"parser_name": name}
    result = client.post_json("/parsers", payload, expected=201)
    return name, result["parser_id"]


def delete_parser(client: DemoClient, parser_name: str) -> None:
    client.delete(f"/parsers/{parser_name}", expected=204)


def create_configuration(client: DemoClient, parser_name: str | None = None) -> Tuple[str, int]:
    name = parser_name or unique_name("Config")
    payload = {
        "parser_name": name,
        "entry_point": "parse_demo",
        "uses_tcp_ip": True,
        "uses_layer_2": False,
        "uses_udp": False,
        "scope": ["general"],
    }
    result = client.post_json("/configurations", payload, expected=201)
    return name, result["id"]


def delete_configuration(client: DemoClient, parser_name: str) -> None:
    client.delete(f"/configurations/{parser_name}", expected=204)


def create_parser_with_configuration(client: DemoClient) -> Tuple[str, int, int]:
    parser_name, parser_id = create_parser(client)
    payload = {
        "entry_point": "parse_demo",
        "uses_tcp_ip": True,
        "uses_layer_2": False,
        "uses_udp": False,
        "scope": ["general"],
    }
    result = client.post_json(f"/parsers/{parser_name}/configuration", payload, expected=201)
    return parser_name, parser_id, result["configuration_id"]


def create_enum_payload() -> dict:
    return {
        "enum_name": unique_name("Enum"),
        "enum_reference": "Demo reference",
        "enum_notes": "Demo notes",
        "enum_size": 8,
        "enum_endianness": "little",
    }


def create_enum(client: DemoClient) -> Tuple[int, dict]:
    payload = create_enum_payload()
    result = client.post_json("/enums", payload, expected=201)
    return result["enum_id"], payload


def create_parser_enum(client: DemoClient, parser_name: str) -> Tuple[int, dict]:
    payload = create_enum_payload()
    result = client.post_json(f"/parsers/{parser_name}/enums", payload, expected=201)
    return result["enum_id"], payload


def create_config_enum(client: DemoClient, parser_name: str) -> Tuple[int, dict]:
    payload = create_enum_payload()
    result = client.post_json(f"/configurations/{parser_name}/enums", payload, expected=201)
    return result["enum_id"], payload


def delete_enum(client: DemoClient, enum_id: int) -> None:
    client.delete(f"/enums/{enum_id}", expected=200)


def create_enum_value_payload() -> dict:
    return {
        "enum_field_name": unique_name("EnumValue"),
        "enum_field_value": "1",
        "enum_log_value": "ENUM_ONE",
        "enum_field_note": "Demo enum value",
    }


def create_enum_value(client: DemoClient, enum_id: int) -> Tuple[int, dict]:
    payload = create_enum_value_payload()
    result = client.post_json(f"/enums/{enum_id}/enumvalues", payload, expected=201)
    return result["enum_field_id"], payload


def delete_enum_value(client: DemoClient, value_id: int) -> None:
    client.delete(f"/enumvalues/{value_id}", expected=200)


def create_bitfield_payload() -> dict:
    return {
        "bitfield_name": unique_name("Bitfield"),
        "bitfield_reference": "Demo bitfield",
        "bitfield_note": "Demo note",
        "bitfield_size": 32,
        "bitfield_endianness": "little",
    }


def create_bitfield(client: DemoClient, configuration_id: int | None = None) -> Tuple[int, dict]:
    payload = create_bitfield_payload()
    if configuration_id is not None:
        payload["configuration_id"] = configuration_id
    result = client.post_json("/bitfields", payload, expected=201)
    return result["bitfield_id"], payload


def create_config_bitfield(client: DemoClient, parser_name: str) -> Tuple[int, dict]:
    payload = create_bitfield_payload()
    result = client.post_json(f"/parsers/{parser_name}/bitfields", payload, expected=201)
    return result["bitfield_id"], payload


def delete_bitfield(client: DemoClient, bitfield_id: int) -> None:
    client.delete(f"/bitfields/{bitfield_id}", expected=200)


def create_bitfield_field_payload() -> dict:
    return {
        "bitfield_field_name": unique_name("BitfieldField"),
        "bitfield_field_type": "uint",
        "bitfield_field_starting_bit": 0,
        "bitfield_field_ending_bit": 0,
    }


def create_bitfield_field(client: DemoClient, bitfield_id: int) -> Tuple[int, dict]:
    payload = create_bitfield_field_payload()
    result = client.post_json(f"/bitfields/{bitfield_id}/bitfield_fields", payload, expected=201)
    return result["bitfield_field_id"], payload


def delete_bitfield_field(client: DemoClient, field_id: int) -> None:
    client.delete(f"/bitfield_fields/{field_id}", expected=200)


def create_object_payload() -> dict:
    return {
        "object_name": unique_name("Object"),
        "object_reference": "Demo object",
        "object_note": "Demo note",
        "log_independently": True,
        "log_with_parent": False,
    }


def create_object(client: DemoClient, configuration_id: int | None = None) -> Tuple[str, int, dict]:
    payload = create_object_payload()
    if configuration_id is not None:
        payload["configuration_id"] = configuration_id
    result = client.post_json("/objects", payload, expected=201)
    return payload["object_name"], result["object_id"], payload


def create_config_object(client: DemoClient, parser_name: str) -> Tuple[str, int, dict]:
    payload = create_object_payload()
    result = client.post_json(f"/parsers/{parser_name}/objects", payload, expected=201)
    return payload["object_name"], result["object_id"], payload


def delete_object(client: DemoClient, object_id: int) -> None:
    client.delete(f"/objects/{object_id}", expected=200)


def create_object_field_payload() -> dict:
    return {
        "object_field_offset": 0,
        "object_field_name": unique_name("Field"),
        "object_field_type": "uint",
        "object_field_size": 8,
    }


def create_object_field(client: DemoClient, object_id: int) -> Tuple[int, dict]:
    payload = create_object_field_payload()
    result = client.post_json(f"/objects/{object_id}/fields", payload, expected=201)
    return result["object_field_id"], payload


def delete_object_field(client: DemoClient, field_id: int) -> None:
    client.delete(f"/object_fields/{field_id}", expected=200)


def create_until_conditional_payload() -> dict:
    return {
        "condition_type": "size",
        "indicator": "length",
        "minus": 1,
    }


def create_until_conditional(client: DemoClient, field_id: int) -> Tuple[int, dict]:
    payload = create_until_conditional_payload()
    result = client.post_json(f"/object_fields/{field_id}/until_conditionals", payload, expected=201)
    return result["until_conditional_id"], payload


def create_conditional_tuple_payload() -> dict:
    return {
        "indicator": "flag",
        "operator": "==",
        "value": 1,
    }


def create_conditional_tuple(client: DemoClient, conditional_field_id: int) -> Tuple[int, dict]:
    payload = create_conditional_tuple_payload()
    result = client.post_json(
        f"/conditional_fields/{conditional_field_id}/conditional_tuples",
        payload,
        expected=201,
    )
    return result["tuple_id"], payload


def create_conditional_field_payload(tuple_ids: list[int] | None = None) -> dict:
    payload = {
        "conditional_and": True,
        "conditional_or": False,
    }
    if tuple_ids is not None:
        payload["conditional_tuples"] = tuple_ids
    return payload


def create_conditional_field(client: DemoClient, field_id: int, tuple_ids: list[int] | None = None) -> Tuple[int, dict]:
    payload = create_conditional_field_payload(tuple_ids)
    result = client.post_json(f"/object_fields/{field_id}/conditional_fields", payload, expected=201)
    return result["conditional_field_id"], payload


def create_object_dependency_payload() -> dict:
    return {
        "name": unique_name("Dependency"),
        "type": "uint",
        "size": 8,
    }


def create_object_dependency(client: DemoClient, object_id: int) -> Tuple[int, dict]:
    payload = create_object_dependency_payload()
    result = client.post_json(f"/objects/{object_id}/dependencies", payload, expected=201)
    return result["id"], payload


def create_switch_payload() -> dict:
    return {
        "name": unique_name("Switch"),
        "until_condition": None,
        "default_action": {
            "type": "uint",
            "name": "DefaultAction",
            "size": 8,
        },
    }


def create_switch(client: DemoClient, object_id: int) -> Tuple[int, dict]:
    payload = create_switch_payload()
    result = client.post_json(f"/objects/{object_id}/switches", payload, expected=201)
    return result["id"], payload


def create_scoped_switch(client: DemoClient, parser_name: str, object_id: int) -> Tuple[int, dict]:
    payload = create_switch_payload()
    result = client.post_json(f"/configurations/{parser_name}/objects/{object_id}/switches", payload, expected=201)
    return result["id"], payload


def delete_switch(client: DemoClient, switch_id: int) -> None:
    client.delete(f"/switches/{switch_id}", expected=204)


def create_switch_dependency_payload() -> dict:
    return {
        "name": unique_name("SwitchDep"),
        "type": "uint",
        "size": 8,
    }


def create_switch_dependency(client: DemoClient, switch_id: int) -> Tuple[int, dict]:
    payload = create_switch_dependency_payload()
    result = client.post_json(f"/switches/{switch_id}/dependencies", payload, expected=201)
    return result["id"], payload


def delete_switch_dependency(client: DemoClient, dep_id: int) -> None:
    client.delete(f"/switch-dependencies/{dep_id}", expected=204)


def create_switch_option_payload() -> dict:
    return {
        "value": "1",
        "action_name": "OptionAction",
        "action_type": "uint",
        "action_size": 8,
    }


def create_switch_option(client: DemoClient, switch_id: int) -> Tuple[int, dict]:
    payload = create_switch_option_payload()
    result = client.post_json(f"/switches/{switch_id}/options", payload, expected=201)
    return result["id"], payload


def delete_switch_option(client: DemoClient, option_id: int) -> None:
    client.delete(f"/switch-options/{option_id}", expected=204)


def create_port_tuple(client: DemoClient, configuration_id: int | None = None) -> Tuple[int, dict]:
    payload = {"tcp_or_udp": "tcp", "number": 443}
    if configuration_id is not None:
        payload["configuration_id"] = configuration_id
    result = client.post_json("/port_tuple", payload, expected=201)
    return result["port_tuple_id"], payload


def create_scope(client: DemoClient, configuration_id: int | None = None) -> Tuple[int, dict]:
    payload = {"name": unique_name("Scope")}
    if configuration_id is not None:
        payload["configuration_id"] = configuration_id
    result = client.post_json("/scopes", payload, expected=201)
    return result["scope_id"], payload


def create_user_type(client: DemoClient, configuration_id: int | None = None) -> Tuple[int, dict]:
    payload = {"type_name": unique_name("UserType"), "function_name": "fn", "return_type": "uint"}
    if configuration_id is not None:
        payload["configuration_id"] = configuration_id
    result = client.post_json("/user_types", payload, expected=201)
    return result["user_type_id"], payload


def create_copyright(client: DemoClient, configuration_id: int | None = None) -> Tuple[int, dict]:
    payload = {
        "copyright_holder_name": "Demo Holder",
        "copyright_contact_email": "demo@example.com",
        "license": "MIT",
    }
    if configuration_id is not None:
        payload["configuration_id"] = configuration_id
    result = client.post_json("/copyright", payload, expected=201)
    return result["copyright_id"], payload


def create_porttuple_legacy(client: DemoClient, configuration_id: int | None = None) -> Tuple[int, dict]:
    payload = {"protocol": "udp", "port": 53}
    if configuration_id is not None:
        payload["configuration_id"] = configuration_id
    result = client.post_json("/porttuples", payload, expected=201)
    return result["id"], payload


def create_usertype_legacy(client: DemoClient, configuration_id: int | None = None) -> Tuple[int, dict]:
    payload = {"type_name": unique_name("LegacyType"), "func_name": "legacy_fn", "return_type": "uint"}
    if configuration_id is not None:
        payload["configuration_id"] = configuration_id
    result = client.post_json("/usertypes", payload, expected=201)
    return result["id"], payload


def delete_porttuple_legacy(client: DemoClient, porttuple_id: int) -> None:
    client.delete(f"/porttuples/{porttuple_id}", expected=204)


def delete_usertype_legacy(client: DemoClient, usertype_id: int) -> None:
    client.delete(f"/usertypes/{usertype_id}", expected=204)
