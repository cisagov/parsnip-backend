from __future__ import annotations

from typing import Callable, Dict

from ._client import DemoClient, section, show, log
from ._fixtures import (
    create_parser,
    delete_parser,
    create_parser_configuration,
    delete_parser_configuration,
    create_parser_with_configuration,
    create_enum,
    create_parser_enum,
    create_enum_payload,
    delete_enum,
    create_enum_value,
    delete_enum_value,
    create_bitfield,
    create_parser_bitfield,
    delete_bitfield,
    create_bitfield_field,
    delete_bitfield_field,
    create_object,
    create_parser_object,
    delete_object,
    create_object_field,
    delete_object_field,
    create_input,
    delete_input,
    create_until_conditional,
    delete_until_conditional,
    create_conditional_field,
    delete_conditional_field,
    create_conditional_tuple,
    delete_conditional_tuple,
    create_switch,
    create_parser_switch,
    delete_switch,
    create_switch_action,
    delete_switch_action,
    create_switch_option,
    delete_switch_option,
    create_dependency,
    delete_dependency,
    create_port_tuple,
    delete_port_tuple,
    create_scope,
    delete_scope,
    create_user_type,
    delete_user_type,
    create_copyright,
    delete_copyright,
    create_configuration_port_tuple,
    create_configuration_scope,
    create_configuration_user_type,
    create_configuration_copyright,
)


EndpointFn = Callable[[str], None]


def demo_root_index(base_url: str) -> None:
    client = DemoClient(base_url)
    section("GET /")
    data = client.get_json("/")
    show("Response", data)


def demo_root_health(base_url: str) -> None:
    client = DemoClient(base_url)
    section("GET /health")
    data = client.get_json("/health")
    show("Response", data)


def demo_parsers_root(base_url: str) -> None:
    client = DemoClient(base_url)
    section("GET/POST /parsers")
    before = client.get_json("/parsers")
    show("Before", before)

    parser_name, parser_id = create_parser(client)
    created = client.get_json(f"/parsers/{parser_id}")
    show("Created", created)

    after = client.get_json("/parsers")
    show("After", after)

    delete_parser(client, parser_id)
    cleanup = client.get_json("/parsers")
    show("After cleanup", cleanup)


def demo_parsers_item(base_url: str) -> None:
    client = DemoClient(base_url)
    section("GET/PUT/DELETE /parsers/<parser_id>")
    parser_name, parser_id = create_parser(client)

    enum_id, _ = create_enum(client)
    bitfield_id, _ = create_bitfield(client)
    object_id, _ = create_object(client)
    switch_id, _ = create_switch(client)

    updated = client.put_json(
        f"/parsers/{parser_id}",
        {
            "parser_name": parser_name,
            "enum_ids": [enum_id],
            "bitfield_ids": [bitfield_id],
            "object_ids": [object_id],
            "switch_ids": [switch_id],
        },
        expected=200,
    )
    show("PUT", updated)

    retrieved = client.get_json(f"/parsers/{parser_id}")
    show("GET", retrieved)

    delete_enum(client, enum_id)
    delete_bitfield(client, bitfield_id)
    delete_object(client, object_id)
    delete_switch(client, switch_id)
    delete_parser(client, parser_id)


def demo_parsers_configuration(base_url: str) -> None:
    client = DemoClient(base_url)
    section("GET/POST/PUT/DELETE /parsers/<parser_id>/configuration")
    _, parser_id = create_parser(client)

    missing = client.request("GET", f"/parsers/{parser_id}/configuration", expected=404)
    show("Before", missing.json())

    configuration_id = create_parser_configuration(client, parser_id)
    show("POST", {"configuration_id": configuration_id})

    retrieved = client.get_json(f"/parsers/{parser_id}/configuration")
    show("GET", retrieved)

    alternate_payload = {
        "entry_point": "parse_demo_updated",
        "uses_tcp": True,
        "uses_layer_2": False,
        "uses_udp": False,
        "version": "2.0.0",
        "short_description": "Updated",
        "long_description": "Updated configuration",
    }
    alternate_configuration_id = client.post_json("/configurations", alternate_payload, expected=201)["configuration_id"]
    client.put_json(
        f"/parsers/{parser_id}/configuration",
        {"configuration_id": alternate_configuration_id},
        expected=200,
    )
    updated = client.get_json(f"/parsers/{parser_id}/configuration")
    show("After association update", updated)

    delete_parser_configuration(client, parser_id)
    client.delete(f"/configurations/{configuration_id}", expected=200)
    client.delete(f"/configurations/{alternate_configuration_id}", expected=200)
    delete_parser(client, parser_id)


def demo_parsers_enums(base_url: str) -> None:
    client = DemoClient(base_url)
    section("GET/POST/PUT/DELETE /parsers/<parser_id>/enums")
    _, parser_id = create_parser(client)

    before = client.get_json(f"/parsers/{parser_id}/enums")
    show("Before", before)

    enum_id, _ = create_parser_enum(client, parser_id)
    after = client.get_json(f"/parsers/{parser_id}/enums")
    show("After", after)

    global_enum_id, _ = create_enum(client)
    client.put_json(f"/parsers/{parser_id}/enums", {"enum_id": global_enum_id}, expected=204)

    client.request("DELETE", f"/parsers/{parser_id}/enums", json_body={"enum_id": enum_id}, expected=204)

    delete_enum(client, enum_id)
    delete_enum(client, global_enum_id)
    delete_parser(client, parser_id)


def demo_parsers_bitfields(base_url: str) -> None:
    client = DemoClient(base_url)
    section("GET/POST/PUT/DELETE /parsers/<parser_id>/bitfields")
    _, parser_id = create_parser(client)

    before = client.get_json(f"/parsers/{parser_id}/bitfields")
    show("Before", before)

    bitfield_id, _ = create_parser_bitfield(client, parser_id)
    after = client.get_json(f"/parsers/{parser_id}/bitfields")
    show("After", after)

    global_bitfield_id, _ = create_bitfield(client)
    client.put_json(f"/parsers/{parser_id}/bitfields", {"bitfield_id": global_bitfield_id}, expected=204)

    client.request("DELETE", f"/parsers/{parser_id}/bitfields", json_body={"bitfield_id": bitfield_id}, expected=204)

    delete_bitfield(client, bitfield_id)
    delete_bitfield(client, global_bitfield_id)
    delete_parser(client, parser_id)


def demo_parsers_objects(base_url: str) -> None:
    client = DemoClient(base_url)
    section("GET/POST/PUT/DELETE /parsers/<parser_id>/objects")
    _, parser_id = create_parser(client)

    before = client.get_json(f"/parsers/{parser_id}/objects")
    show("Before", before)

    object_id, _ = create_parser_object(client, parser_id)
    after = client.get_json(f"/parsers/{parser_id}/objects")
    show("After", after)

    global_object_id, _ = create_object(client)
    client.put_json(f"/parsers/{parser_id}/objects", {"object_id": global_object_id}, expected=204)

    client.request("DELETE", f"/parsers/{parser_id}/objects", json_body={"object_id": object_id}, expected=204)

    delete_object(client, object_id)
    delete_object(client, global_object_id)
    delete_parser(client, parser_id)


def demo_parsers_switches(base_url: str) -> None:
    client = DemoClient(base_url)
    section("GET/POST/PUT/DELETE /parsers/<parser_id>/switches")
    _, parser_id = create_parser(client)

    before = client.get_json(f"/parsers/{parser_id}/switches")
    show("Before", before)

    switch_id, _ = create_parser_switch(client, parser_id)
    after = client.get_json(f"/parsers/{parser_id}/switches")
    show("After", after)

    global_switch_id, _ = create_switch(client)
    client.put_json(f"/parsers/{parser_id}/switches", {"switch_id": global_switch_id}, expected=204)

    client.request("DELETE", f"/parsers/{parser_id}/switches", json_body={"switch_id": switch_id}, expected=204)

    delete_switch(client, switch_id)
    delete_switch(client, global_switch_id)
    delete_parser(client, parser_id)


def demo_configuration_port_tuple(base_url: str) -> None:
    client = DemoClient(base_url)
    section("GET/POST/PUT/DELETE /configurations/<configuration_id>/port_tuples")
    _, parser_id, config_id = create_parser_with_configuration(client)

    before = client.get_json(f"/configurations/{config_id}/port_tuples")
    show("Before", before)

    port_tuple_id, _ = create_configuration_port_tuple(client, config_id)
    after = client.get_json(f"/configurations/{config_id}/port_tuples")
    show("After", after)

    global_port_id, _ = create_port_tuple(client)
    client.put_json(f"/configurations/{config_id}/port_tuples", {"port_tuple_id": global_port_id}, expected=204)

    client.request("DELETE", f"/configurations/{config_id}/port_tuples", json_body={"port_tuple_id": port_tuple_id}, expected=204)

    delete_port_tuple(client, port_tuple_id)
    delete_port_tuple(client, global_port_id)
    delete_parser_configuration(client, parser_id)
    delete_parser(client, parser_id)


def demo_configuration_scope(base_url: str) -> None:
    client = DemoClient(base_url)
    section("GET/POST/PUT/DELETE /configurations/<configuration_id>/scopes")
    _, parser_id, config_id = create_parser_with_configuration(client)

    before = client.get_json(f"/configurations/{config_id}/scopes")
    show("Before", before)

    scope_id, _ = create_configuration_scope(client, config_id)
    after = client.get_json(f"/configurations/{config_id}/scopes")
    show("After", after)

    global_scope_id, _ = create_scope(client)
    client.put_json(f"/configurations/{config_id}/scopes", {"scope_id": global_scope_id}, expected=204)

    client.request("DELETE", f"/configurations/{config_id}/scopes", json_body={"scope_id": scope_id}, expected=204)

    delete_scope(client, scope_id)
    delete_scope(client, global_scope_id)
    delete_parser_configuration(client, parser_id)
    delete_parser(client, parser_id)


def demo_configuration_user_types(base_url: str) -> None:
    client = DemoClient(base_url)
    section("GET/POST/PUT/DELETE /configurations/<configuration_id>/user_types")
    _, parser_id, config_id = create_parser_with_configuration(client)

    before = client.get_json(f"/configurations/{config_id}/user_types")
    show("Before", before)

    user_type_id, _ = create_configuration_user_type(client, config_id)
    after = client.get_json(f"/configurations/{config_id}/user_types")
    show("After", after)

    global_user_type_id, _ = create_user_type(client)
    client.put_json(f"/configurations/{config_id}/user_types", {"user_type_id": global_user_type_id}, expected=204)

    client.request("DELETE", f"/configurations/{config_id}/user_types", json_body={"user_type_id": user_type_id}, expected=204)

    delete_user_type(client, user_type_id)
    delete_user_type(client, global_user_type_id)
    delete_parser_configuration(client, parser_id)
    delete_parser(client, parser_id)


def demo_configuration_copyright(base_url: str) -> None:
    client = DemoClient(base_url)
    section("GET/POST/PUT/DELETE /configurations/<configuration_id>/copyright_entries")
    _, parser_id, config_id = create_parser_with_configuration(client)

    before = client.get_json(f"/configurations/{config_id}/copyright_entries")
    show("Before", before)

    copyright_id, _ = create_configuration_copyright(client, config_id)
    retrieved = client.get_json(f"/configurations/{config_id}/copyright_entries")
    show("After", retrieved)

    global_copyright_id, _ = create_copyright(client)
    client.put_json(
        f"/configurations/{config_id}/copyright_entries",
        {"copyright_id": global_copyright_id},
        expected=204,
    )

    client.request(
        "DELETE",
        f"/configurations/{config_id}/copyright_entries",
        json_body={"copyright_id": global_copyright_id},
        expected=204,
    )

    delete_copyright(client, copyright_id)
    delete_copyright(client, global_copyright_id)
    delete_parser_configuration(client, parser_id)
    delete_parser(client, parser_id)


def demo_port_tuple_root(base_url: str) -> None:
    client = DemoClient(base_url)
    section("GET/POST/PUT/DELETE /port_tuples")
    before = client.get_json("/port_tuples")
    show("Before", before)

    port_tuple_id, _ = create_port_tuple(client)
    retrieved = client.get_json(f"/port_tuples/{port_tuple_id}")
    show("GET", retrieved)

    client.put_json(f"/port_tuples/{port_tuple_id}", {"tcp_or_udp": "udp", "number": 53}, expected=204)
    delete_port_tuple(client, port_tuple_id)


def demo_scopes_root(base_url: str) -> None:
    client = DemoClient(base_url)
    section("GET/POST/PUT/DELETE /scopes")
    before = client.get_json("/scopes")
    show("Before", before)

    scope_id, _ = create_scope(client)
    retrieved = client.get_json(f"/scopes/{scope_id}")
    show("GET", retrieved)

    client.put_json(f"/scopes/{scope_id}", {"name": "updated-scope"}, expected=204)
    delete_scope(client, scope_id)


def demo_user_types_root(base_url: str) -> None:
    client = DemoClient(base_url)
    section("GET/POST/PUT/DELETE /user_types")
    before = client.get_json("/user_types")
    show("Before", before)

    user_type_id, _ = create_user_type(client)
    retrieved = client.get_json(f"/user_types/{user_type_id}")
    show("GET", retrieved)

    client.put_json(
        f"/user_types/{user_type_id}",
        {"type_name": "UpdatedType", "function_name": "fn", "return_type": "uint"},
        expected=204,
    )
    delete_user_type(client, user_type_id)


def demo_copyright_root(base_url: str) -> None:
    client = DemoClient(base_url)
    section("GET/POST/PUT/DELETE /copyright_entries")
    before = client.get_json("/copyright_entries")
    show("Before", before)

    copyright_id, _ = create_copyright(client)
    retrieved = client.get_json(f"/copyright_entries/{copyright_id}")
    show("GET", retrieved)

    client.put_json(
        f"/copyright_entries/{copyright_id}",
        {
            "copyright_holder_name": "Updated Holder",
            "copyright_contact_email": "updated@example.com",
            "license": "Apache-2.0",
        },
        expected=204,
    )
    delete_copyright(client, copyright_id)


def demo_enums_root(base_url: str) -> None:
    client = DemoClient(base_url)
    section("GET/POST/PUT/DELETE /enums")
    before = client.get_json("/enums")
    show("Before", before)

    enum_id, _ = create_enum(client)
    retrieved = client.get_json(f"/enums/{enum_id}")
    show("GET", retrieved)

    client.put_json(
        f"/enums/{enum_id}",
        {
            "enum_name": "UpdatedEnum",
            "enum_size": 8,
            "enum_endianness": "little",
        },
        expected=204,
    )
    delete_enum(client, enum_id)

    value_id_one, _ = create_enum_value(client)
    value_id_two, _ = create_enum_value(client, value=2)
    full_payload = create_enum_payload()
    full_payload["enum_value_ids"] = [value_id_one, value_id_two]
    full_create = client.post_json("/enums", full_payload, expected=201)
    full_enum_id = full_create["enum_id"]
    full_retrieved = client.get_json(f"/enums/{full_enum_id}")
    show("With optional fields", full_retrieved)

    minimal_seed = create_enum_payload()
    minimal_payload = {
        "enum_name": minimal_seed["enum_name"],
        "enum_size": minimal_seed["enum_size"],
    }
    minimal_create = client.post_json("/enums", minimal_payload, expected=201)
    minimal_enum_id = minimal_create["enum_id"]
    minimal_retrieved = client.get_json(f"/enums/{minimal_enum_id}")
    show("Without optional fields", minimal_retrieved)

    delete_enum_value(client, value_id_one)
    delete_enum_value(client, value_id_two)
    delete_enum(client, full_enum_id)
    delete_enum(client, minimal_enum_id)


def demo_enumvalues_root(base_url: str) -> None:
    client = DemoClient(base_url)
    section("GET/POST/PUT/DELETE /enum_values")
    before = client.get_json("/enum_values")
    show("Before", before)

    value_id, _ = create_enum_value(client)
    retrieved = client.get_json(f"/enum_values/{value_id}")
    show("GET", retrieved)

    client.put_json(
        f"/enum_values/{value_id}",
        {
            "enum_value_name": "UpdatedValue",
            "enum_value": 2,
            "enum_log_value": "ENUM_TWO",
        },
        expected=204,
    )
    delete_enum_value(client, value_id)


def demo_enums_enumvalues(base_url: str) -> None:
    client = DemoClient(base_url)
    section("GET/POST/PUT/DELETE /enums/<id>/enum_values")
    enum_id, _ = create_enum(client)

    before = client.get_json(f"/enums/{enum_id}/enum_values")
    show("Before", before)

    value_id, _ = create_enum_value(client, enum_id)
    after = client.get_json(f"/enums/{enum_id}/enum_values")
    show("After", after)

    global_value_id, _ = create_enum_value(client, value=2)
    client.put_json(f"/enums/{enum_id}/enum_values", {"enum_value_id": global_value_id}, expected=204)

    client.request("DELETE", f"/enums/{enum_id}/enum_values", json_body={"enum_value_id": value_id}, expected=204)

    delete_enum_value(client, value_id)
    delete_enum_value(client, global_value_id)
    delete_enum(client, enum_id)


def demo_bitfields_root(base_url: str) -> None:
    client = DemoClient(base_url)
    section("GET/POST/PUT/DELETE /bitfields")
    before = client.get_json("/bitfields")
    show("Before", before)

    bitfield_id, _ = create_bitfield(client)
    retrieved = client.get_json(f"/bitfields/{bitfield_id}")
    show("GET", retrieved)

    client.put_json(
        f"/bitfields/{bitfield_id}",
        {
            "bitfield_name": "UpdatedBitfield",
            "bitfield_size": 32,
            "bitfield_endianness": "little",
        },
        expected=204,
    )
    delete_bitfield(client, bitfield_id)


def demo_bitfield_fields_root(base_url: str) -> None:
    client = DemoClient(base_url)
    section("Bitfield fields endpoints")
    bitfield_id, _ = create_bitfield(client)

    before = client.get_json(f"/bitfields/{bitfield_id}/bitfield_fields")
    show("Before", before)

    field_id, _ = create_bitfield_field(client)
    client.put_json(
        f"/bitfields/{bitfield_id}/bitfield_fields",
        {"bitfield_field_id": field_id},
        expected=204,
    )

    after = client.get_json(f"/bitfields/{bitfield_id}/bitfield_fields")
    show("After", after)

    client.request(
        "DELETE",
        f"/bitfields/{bitfield_id}/bitfield_fields",
        json_body={"bitfield_field_id": field_id},
        expected=204,
    )

    attached_id, _ = create_bitfield_field(client, bitfield_id)
    retrieved = client.get_json(f"/bitfield_fields/{attached_id}")
    show("Attached", retrieved)

    delete_bitfield_field(client, attached_id)
    delete_bitfield_field(client, field_id)
    delete_bitfield(client, bitfield_id)


def demo_objects_root(base_url: str) -> None:
    client = DemoClient(base_url)
    section("GET/POST/PUT/DELETE /objects")
    before = client.get_json("/objects")
    show("Before", before)

    object_id, _ = create_object(client)
    retrieved = client.get_json(f"/objects/{object_id}")
    show("GET", retrieved)

    client.put_json(
        f"/objects/{object_id}",
        {
            "object_name": "UpdatedObject",
            "log_independently": True,
            "log_with_parent": False,
        },
        expected=204,
    )
    delete_object(client, object_id)


def demo_object_fields_root(base_url: str) -> None:
    client = DemoClient(base_url)
    section("Object field endpoints")
    object_id, _ = create_object(client)

    before = client.get_json(f"/objects/{object_id}/object_fields")
    show("Before", before)

    field_id, _ = create_object_field(client)
    client.put_json(
        f"/objects/{object_id}/object_fields",
        {"object_field_id": field_id},
        expected=204,
    )

    after = client.get_json(f"/objects/{object_id}/object_fields")
    show("After", after)

    client.request(
        "DELETE",
        f"/objects/{object_id}/object_fields",
        json_body={"object_field_id": field_id},
        expected=204,
    )

    attached_id, _ = create_object_field(client, object_id)
    retrieved = client.get_json(f"/object_fields/{attached_id}")
    show("Attached", retrieved)

    delete_object_field(client, attached_id)
    delete_object_field(client, field_id)
    delete_object(client, object_id)


def demo_inputs_root(base_url: str) -> None:
    client = DemoClient(base_url)
    section("Input endpoints")
    object_id, _ = create_object(client)
    field_id, _ = create_object_field(client, object_id)

    before = client.get_json(f"/object_fields/{field_id}/inputs")
    show("Before", before)

    input_id, _ = create_input(client)
    client.put_json(
        f"/object_fields/{field_id}/inputs",
        {"input_id": input_id},
        expected=204,
    )

    after = client.get_json(f"/object_fields/{field_id}/inputs")
    show("After", after)

    client.request(
        "DELETE",
        f"/object_fields/{field_id}/inputs",
        json_body={"input_id": input_id},
        expected=204,
    )

    attached_id, _ = create_input(client, field_id)
    retrieved = client.get_json(f"/inputs/{attached_id}")
    show("Attached", retrieved)

    delete_input(client, attached_id)
    delete_input(client, input_id)
    delete_object_field(client, field_id)
    delete_object(client, object_id)


def demo_until_conditionals_root(base_url: str) -> None:
    client = DemoClient(base_url)
    section("Until conditional endpoints")
    object_id, _ = create_object(client)
    field_id, _ = create_object_field(client, object_id)

    before = client.get_json(f"/object_fields/{field_id}/until_conditionals")
    show("Before", before)

    until_id, _ = create_until_conditional(client)
    client.put_json(
        f"/object_fields/{field_id}/until_conditionals",
        {"until_conditional_id": until_id},
        expected=204,
    )

    after = client.get_json(f"/object_fields/{field_id}/until_conditionals")
    show("After", after)

    client.request(
        "DELETE",
        f"/object_fields/{field_id}/until_conditionals",
        json_body={"until_conditional_id": until_id},
        expected=204,
    )

    attached_id, _ = create_until_conditional(client, field_id)
    retrieved = client.get_json(f"/until_conditionals/{attached_id}")
    show("Attached", retrieved)

    delete_until_conditional(client, attached_id)
    delete_until_conditional(client, until_id)
    delete_object_field(client, field_id)
    delete_object(client, object_id)


def demo_conditional_fields_root(base_url: str) -> None:
    client = DemoClient(base_url)
    section("Conditional field endpoints")
    object_id, _ = create_object(client)
    field_id, _ = create_object_field(client, object_id)

    before = client.get_json(f"/object_fields/{field_id}/conditional_fields")
    show("Before", before)

    conditional_id, _ = create_conditional_field(client)
    client.put_json(
        f"/object_fields/{field_id}/conditional_fields",
        {"conditional_field_id": conditional_id},
        expected=204,
    )

    after = client.get_json(f"/object_fields/{field_id}/conditional_fields")
    show("After", after)

    client.request(
        "DELETE",
        f"/object_fields/{field_id}/conditional_fields",
        json_body={"conditional_field_id": conditional_id},
        expected=204,
    )

    attached_id, _ = create_conditional_field(client, field_id)
    retrieved = client.get_json(f"/conditional_fields/{attached_id}")
    show("Attached", retrieved)

    delete_conditional_field(client, attached_id)
    delete_conditional_field(client, conditional_id)
    delete_object_field(client, field_id)
    delete_object(client, object_id)


def demo_conditional_tuples_root(base_url: str) -> None:
    client = DemoClient(base_url)
    section("Conditional tuple endpoints")
    object_id, _ = create_object(client)
    field_id, _ = create_object_field(client, object_id)
    conditional_id, _ = create_conditional_field(client, field_id)

    before = client.get_json(f"/conditional_fields/{conditional_id}/conditional_tuples")
    show("Before", before)

    tuple_id, _ = create_conditional_tuple(client)
    client.put_json(
        f"/conditional_fields/{conditional_id}/conditional_tuples",
        {"conditional_tuple_id": tuple_id},
        expected=204,
    )

    after = client.get_json(f"/conditional_fields/{conditional_id}/conditional_tuples")
    show("After", after)

    client.request(
        "DELETE",
        f"/conditional_fields/{conditional_id}/conditional_tuples",
        json_body={"conditional_tuple_id": tuple_id},
        expected=204,
    )

    attached_id, _ = create_conditional_tuple(client, conditional_id)
    retrieved = client.get_json(f"/conditional_tuples/{attached_id}")
    show("Attached", retrieved)

    delete_conditional_tuple(client, attached_id)
    delete_conditional_tuple(client, tuple_id)
    delete_conditional_field(client, conditional_id)
    delete_object_field(client, field_id)
    delete_object(client, object_id)


def demo_switches_root(base_url: str) -> None:
    client = DemoClient(base_url)
    section("Switch endpoints")
    before = client.get_json("/switches")
    show("Before", before)

    action_id, _ = create_switch_action(client)
    option_id, _ = create_switch_option(client, action_id)

    switch_id, _ = create_switch(client, [option_id])
    retrieved = client.get_json(f"/switches/{switch_id}")
    show("GET", retrieved)

    client.put_json(
        f"/switches/{switch_id}",
        {"switch_name": "UpdatedSwitch", "switch_option_ids": [option_id]},
        expected=204,
    )

    delete_switch(client, switch_id)
    delete_switch_option(client, option_id)
    delete_switch_action(client, action_id)


def demo_switch_options_root(base_url: str) -> None:
    client = DemoClient(base_url)
    section("Switch option endpoints")
    action_id, _ = create_switch_action(client)

    before = client.get_json("/switch_options")
    show("Before", before)

    option_id, _ = create_switch_option(client, action_id)
    retrieved = client.get_json(f"/switch_options/{option_id}")
    show("GET", retrieved)

    client.put_json(f"/switch_options/{option_id}", {"switch_option_value": "2"}, expected=204)
    delete_switch_option(client, option_id)
    delete_switch_action(client, action_id)


def demo_switch_actions_root(base_url: str) -> None:
    client = DemoClient(base_url)
    section("Switch action endpoints")
    before = client.get_json("/switch_actions")
    show("Before", before)

    action_id, _ = create_switch_action(client)
    retrieved = client.get_json(f"/switch_actions/{action_id}")
    show("GET", retrieved)

    client.put_json(
        f"/switch_actions/{action_id}",
        {
            "switch_action_name": "UpdatedAction",
            "switch_action_type": "uint",
            "switch_action_reference_type": "uint",
            "switch_action_scope": "general",
        },
        expected=204,
    )
    delete_switch_action(client, action_id)


def demo_dependencies_root(base_url: str) -> None:
    client = DemoClient(base_url)
    section("Dependency endpoints")
    before = client.get_json("/dependencies")
    show("Before", before)

    dependency_id, _ = create_dependency(client)
    retrieved = client.get_json(f"/dependencies/{dependency_id}")
    show("GET", retrieved)

    client.put_json(
        f"/dependencies/{dependency_id}",
        {
            "name": "UpdatedDependency",
            "type": "uint",
            "size": 8,
            "reference_type": "uint",
            "scope": "general",
            "endianness": "little",
        },
        expected=204,
    )
    delete_dependency(client, dependency_id)


def demo_dependencies_switch(base_url: str) -> None:
    client = DemoClient(base_url)
    section("Dependency association (switch)")
    switch_id, _ = create_switch(client)
    dependency_id, _ = create_dependency(client)

    client.put_json(
        f"/switches/{switch_id}/dependencies",
        {"dependency_id": dependency_id},
        expected=204,
    )

    associated = client.get_json(f"/switches/{switch_id}/dependencies")
    show("Associated", associated)

    client.request(
        "DELETE",
        f"/switches/{switch_id}/dependencies",
        json_body={"dependency_id": dependency_id},
        expected=204,
    )

    delete_dependency(client, dependency_id)
    delete_switch(client, switch_id)


def demo_dependencies_object(base_url: str) -> None:
    client = DemoClient(base_url)
    section("Dependency association (object)")
    object_id, _ = create_object(client)
    dependency_id, _ = create_dependency(client)

    client.put_json(
        f"/objects/{object_id}/dependencies",
        {"dependency_id": dependency_id},
        expected=204,
    )

    associated = client.get_json(f"/objects/{object_id}/dependencies")
    show("Associated", associated)

    client.request(
        "DELETE",
        f"/objects/{object_id}/dependencies",
        json_body={"dependency_id": dependency_id},
        expected=204,
    )

    delete_dependency(client, dependency_id)
    delete_object(client, object_id)


ENDPOINTS: Dict[str, EndpointFn] = {
    "root_index": demo_root_index,
    "root_health": demo_root_health,
    "parsers_root": demo_parsers_root,
    "parsers_item": demo_parsers_item,
    "parsers_configuration": demo_parsers_configuration,
    "parsers_enums": demo_parsers_enums,
    "parsers_bitfields": demo_parsers_bitfields,
    "parsers_objects": demo_parsers_objects,
    "parsers_switches": demo_parsers_switches,
    "configuration_port_tuples": demo_configuration_port_tuple,
    "configuration_scope": demo_configuration_scope,
    "configuration_user_types": demo_configuration_user_types,
    "configuration_copyright_entries": demo_configuration_copyright,
    "port_tuples_root": demo_port_tuple_root,
    "scopes_root": demo_scopes_root,
    "user_types_root": demo_user_types_root,
    "copyright_root": demo_copyright_root,
    "enums_root": demo_enums_root,
    "enum_values_root": demo_enumvalues_root,
    "enums_enum_values": demo_enums_enumvalues,
    "bitfields_root": demo_bitfields_root,
    "bitfield_fields_root": demo_bitfield_fields_root,
    "objects_root": demo_objects_root,
    "object_fields_root": demo_object_fields_root,
    "inputs_root": demo_inputs_root,
    "until_conditionals_root": demo_until_conditionals_root,
    "conditional_fields_root": demo_conditional_fields_root,
    "conditional_tuples_root": demo_conditional_tuples_root,
    "switches_root": demo_switches_root,
    "switch_options_root": demo_switch_options_root,
    "switch_actions_root": demo_switch_actions_root,
    "dependencies_root": demo_dependencies_root,
    "dependencies_switch": demo_dependencies_switch,
    "dependencies_object": demo_dependencies_object,
}


def run_endpoint(name: str, base_url: str = "http://localhost:5000") -> None:
    if name not in ENDPOINTS:
        raise ValueError(f"Unknown demo endpoint: {name}")
    ENDPOINTS[name](base_url)
