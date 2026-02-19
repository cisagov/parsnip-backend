from __future__ import annotations

import os
from typing import Callable, Dict

from ._client import DemoClient, section, show, log
from ._fixtures import (
    create_parser,
    delete_parser,
    create_configuration,
    delete_configuration,
    create_parser_with_configuration,
    create_enum,
    create_parser_enum,
    create_config_enum,
    delete_enum,
    create_enum_value,
    delete_enum_value,
    create_bitfield,
    create_config_bitfield,
    delete_bitfield,
    create_bitfield_field,
    delete_bitfield_field,
    create_object,
    create_config_object,
    delete_object,
    create_object_field,
    delete_object_field,
    create_until_conditional,
    create_until_conditional_payload,
    create_conditional_field,
    create_conditional_field_payload,
    create_conditional_tuple,
    create_conditional_tuple_payload,
    create_object_dependency,
    create_switch,
    create_scoped_switch,
    delete_switch,
    create_switch_dependency,
    delete_switch_dependency,
    create_switch_option,
    delete_switch_option,
    create_port_tuple,
    create_scope,
    create_user_type,
    create_copyright,
    create_porttuple_legacy,
    create_usertype_legacy,
    delete_porttuple_legacy,
    delete_usertype_legacy,
    create_enum_payload,
    create_enum_value_payload,
    create_bitfield_field_payload,
    create_object_field_payload,
    create_object_dependency_payload,
    create_switch_dependency_payload,
    create_switch_option_payload,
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


def demo_root_export_data(base_url: str) -> None:
    client = DemoClient(base_url)
    section("GET /export_data")
    response = client.request("GET", "/export_data", expected=200)
    log(f"Status: {response.status_code}")
    log(f"Content-Type: {response.headers.get('Content-Type')}")
    log(f"Bytes: {len(response.content)}")


def demo_parsers_root(base_url: str) -> None:
    client = DemoClient(base_url)
    section("GET/POST /parsers")
    before = client.get_json("/parsers")
    show("Before", before)

    parser_name, _ = create_parser(client)
    created = client.get_json(f"/parsers/{parser_name}")
    show("Created", created)

    after = client.get_json("/parsers")
    show("After", after)

    delete_parser(client, parser_name)
    cleanup = client.get_json("/parsers")
    show("After cleanup", cleanup)


def demo_parsers_item(base_url: str) -> None:
    client = DemoClient(base_url)
    section("GET/PUT/DELETE /parsers/<parser_name>")
    parser_name, _ = create_parser(client)

    retrieved = client.get_json(f"/parsers/{parser_name}")
    show("GET", retrieved)

    config_name, config_id = create_configuration(client)
    updated = client.put_json(f"/parsers/{parser_name}", {"configuration_id": config_id}, expected=200)
    show("PUT", updated)

    retrieved_after = client.get_json(f"/parsers/{parser_name}")
    show("GET after update", retrieved_after)

    delete_parser(client, parser_name)
    delete_configuration(client, config_name)
    missing = client.request("GET", f"/parsers/{parser_name}", expected=404)
    show("After delete", missing.json())


def demo_parsers_configuration(base_url: str) -> None:
    client = DemoClient(base_url)
    section("GET/POST /parsers/<parser_name>/configuration")
    parser_name, _ = create_parser(client)

    missing = client.request("GET", f"/parsers/{parser_name}/configuration", expected=404)
    show("Before", missing.json())

    created = client.post_json(
        f"/parsers/{parser_name}/configuration",
        {
            "entry_point": "parse_demo",
            "uses_tcp": True,
            "uses_layer_2": False,
            "uses_udp": False,
            "scope": ["general"],
        },
        expected=201,
    )
    show("POST", created)

    retrieved = client.get_json(f"/parsers/{parser_name}/configuration")
    show("After", retrieved)

    delete_parser(client, parser_name)
    delete_configuration(client, parser_name)
    missing_after = client.request("GET", f"/parsers/{parser_name}/configuration", expected=404)
    show("After cleanup", missing_after.json())


def demo_parsers_enums(base_url: str) -> None:
    client = DemoClient(base_url)
    section("GET/POST /parsers/<parser_name>/enums")
    parser_name, _ = create_parser(client)

    before = client.get_json(f"/parsers/{parser_name}/enums")
    show("Before", before)

    enum_id, payload = create_parser_enum(client, parser_name)
    show("POST payload", payload)

    after = client.get_json(f"/parsers/{parser_name}/enums")
    show("After", after)

    delete_enum(client, enum_id)
    delete_parser(client, parser_name)


def demo_port_tuple_root(base_url: str) -> None:
    client = DemoClient(base_url)
    section("GET/POST /port_tuple")
    config_name, config_id = create_configuration(client)

    before = client.get_json("/port_tuple")
    show("Before", before)

    created_id, payload = create_port_tuple(client, configuration_id=config_id)
    show("POST payload", payload)

    after = client.get_json("/port_tuple")
    show("After", after)

    delete_configuration(client, config_name)


def demo_scopes_root(base_url: str) -> None:
    client = DemoClient(base_url)
    section("GET/POST /scopes")
    config_name, config_id = create_configuration(client)

    before = client.get_json("/scopes")
    show("Before", before)

    created_id, payload = create_scope(client, configuration_id=config_id)
    show("POST payload", payload)

    after = client.get_json("/scopes")
    show("After", after)

    delete_configuration(client, config_name)


def demo_user_types_root(base_url: str) -> None:
    client = DemoClient(base_url)
    section("GET/POST /user_types")
    config_name, config_id = create_configuration(client)

    before = client.get_json("/user_types")
    show("Before", before)

    created_id, payload = create_user_type(client, configuration_id=config_id)
    show("POST payload", payload)

    after = client.get_json("/user_types")
    show("After", after)

    delete_configuration(client, config_name)


def demo_copyright_root(base_url: str) -> None:
    client = DemoClient(base_url)
    section("GET/POST /copyright")
    config_name, config_id = create_configuration(client)

    before = client.get_json("/copyright")
    show("Before", before)

    created_id, payload = create_copyright(client, configuration_id=config_id)
    show("POST payload", payload)

    after = client.get_json("/copyright")
    show("After", after)

    delete_configuration(client, config_name)


def demo_config_port_tuple(base_url: str) -> None:
    client = DemoClient(base_url)
    section("GET/POST /configuration/<id>/port_tuple")
    config_name, config_id = create_configuration(client)

    before = client.get_json(f"/configuration/{config_id}/port_tuple")
    show("Before", before)

    created = client.post_json(
        f"/configuration/{config_id}/port_tuple",
        {"number": 8080, "tcp_or_udp": "tcp"},
        expected=201,
    )
    show("POST", created)

    after = client.get_json(f"/configuration/{config_id}/port_tuple")
    show("After", after)

    delete_configuration(client, config_name)


def demo_config_scope(base_url: str) -> None:
    client = DemoClient(base_url)
    section("GET/POST /configuration/<id>/scope")
    config_name, config_id = create_configuration(client)

    before = client.get_json(f"/configuration/{config_id}/scope")
    show("Before", before)

    created = client.post_json(f"/configuration/{config_id}/scope", {"name": "demo"}, expected=201)
    show("POST", created)

    after = client.get_json(f"/configuration/{config_id}/scope")
    show("After", after)

    delete_configuration(client, config_name)


def demo_config_user_types(base_url: str) -> None:
    client = DemoClient(base_url)
    section("GET/POST /configuration/<id>/user_types")
    config_name, config_id = create_configuration(client)

    before = client.get_json(f"/configuration/{config_id}/user_types")
    show("Before", before)

    payload = {"type_name": "DemoType", "function_name": "demo_fn", "return_type": "uint"}
    created = client.post_json(f"/configuration/{config_id}/user_types", payload, expected=201)
    show("POST", created)

    after = client.get_json(f"/configuration/{config_id}/user_types")
    show("After", after)

    delete_configuration(client, config_name)


def demo_config_copyright(base_url: str) -> None:
    client = DemoClient(base_url)
    section("GET/POST /configuration/<id>/copyright")
    config_name, config_id = create_configuration(client)

    missing = client.request("GET", f"/configuration/{config_id}/copyright", expected=404)
    show("Before", DemoClient._safe_json(missing))

    payload = {
        "copyright_holder_name": "Demo Holder",
        "copyright_contact_email": "demo@example.com",
        "license": "MIT",
    }
    created = client.post_json(f"/configuration/{config_id}/copyright", payload, expected=201)
    show("POST", created)

    after = client.get_json(f"/configuration/{config_id}/copyright")
    show("After", after)

    delete_configuration(client, config_name)


def demo_configurations_root(base_url: str) -> None:
    client = DemoClient(base_url)
    section("GET/POST /configurations")
    before = client.get_json("/configurations")
    show("Before", before)

    config_name, _ = create_configuration(client)
    after = client.get_json("/configurations")
    show("After", after)

    delete_configuration(client, config_name)
    cleanup = client.get_json("/configurations")
    show("After cleanup", cleanup)


def demo_configurations_item(base_url: str) -> None:
    client = DemoClient(base_url)
    section("GET/PUT/DELETE /configurations/<parser_name>")
    config_name, _ = create_configuration(client)

    retrieved = client.get_json(f"/configurations/{config_name}")
    show("GET", retrieved)

    update_payload = {
        "entry_point": "parse_updated",
        "uses_tcp_ip": True,
        "uses_layer_2": False,
        "uses_udp": False,
        "scope": ["general", "demo"],
    }
    updated = client.put_json(f"/configurations/{config_name}", update_payload, expected=200)
    show("PUT", updated)

    retrieved_after = client.get_json(f"/configurations/{config_name}")
    show("GET after update", retrieved_after)

    delete_configuration(client, config_name)
    missing = client.request("GET", f"/configurations/{config_name}", expected=404)
    show("After delete", missing.json())


def demo_configurations_download(base_url: str) -> None:
    client = DemoClient(base_url)
    section("GET /configurations/<parser_name>/download")
    config_name, _ = create_configuration(client)

    response = client.request("GET", f"/configurations/{config_name}/download", expected=200)
    log(f"Status: {response.status_code}")
    log(f"Bytes: {len(response.content)}")

    delete_configuration(client, config_name)


def demo_porttuples_root(base_url: str) -> None:
    client = DemoClient(base_url)
    section("GET/POST /porttuples")
    before = client.get_json("/porttuples")
    show("Before", before)

    porttuple_id, payload = create_porttuple_legacy(client)
    show("POST payload", payload)

    after = client.get_json("/porttuples")
    show("After", after)

    delete_porttuple_legacy(client, porttuple_id)


def demo_porttuples_item(base_url: str) -> None:
    client = DemoClient(base_url)
    section("GET/PUT/DELETE /porttuples/<id>")
    porttuple_id, _ = create_porttuple_legacy(client)

    retrieved = client.get_json(f"/porttuples/{porttuple_id}")
    show("GET", retrieved)

    client.request("PUT", f"/porttuples/{porttuple_id}", json_body={"protocol": "tcp", "port": 8443}, expected=204)
    show("PUT", "No content (204)")

    retrieved_after = client.get_json(f"/porttuples/{porttuple_id}")
    show("GET after update", retrieved_after)

    delete_porttuple_legacy(client, porttuple_id)
    missing = client.request("GET", f"/porttuples/{porttuple_id}", expected=404)
    show("After delete", DemoClient._safe_json(missing))


def demo_usertypes_root(base_url: str) -> None:
    client = DemoClient(base_url)
    section("GET/POST /usertypes")
    before = client.get_json("/usertypes")
    show("Before", before)

    usertype_id, payload = create_usertype_legacy(client)
    show("POST payload", payload)

    after = client.get_json("/usertypes")
    show("After", after)

    delete_usertype_legacy(client, usertype_id)


def demo_usertypes_item(base_url: str) -> None:
    client = DemoClient(base_url)
    section("GET/PUT/DELETE /usertypes/<id>")
    usertype_id, _ = create_usertype_legacy(client)

    retrieved = client.get_json(f"/usertypes/{usertype_id}")
    show("GET", retrieved)

    client.request(
        "PUT",
        f"/usertypes/{usertype_id}",
        json_body={"type_name": "UpdatedType", "func_name": "updated_fn", "return_type": "uint"},
        expected=204,
    )
    show("PUT", "No content (204)")

    retrieved_after = client.get_json(f"/usertypes/{usertype_id}")
    show("GET after update", retrieved_after)

    delete_usertype_legacy(client, usertype_id)
    missing = client.request("GET", f"/usertypes/{usertype_id}", expected=404)
    show("After delete", DemoClient._safe_json(missing))


def demo_enums_root(base_url: str) -> None:
    client = DemoClient(base_url)
    section("GET/POST /enums")
    before = client.get_json("/enums")
    show("Before", before)

    enum_id, payload = create_enum(client)
    show("POST payload", payload)

    after = client.get_json("/enums")
    show("After", after)

    delete_enum(client, enum_id)


def demo_enums_item(base_url: str) -> None:
    client = DemoClient(base_url)
    section("GET/PUT/DELETE /enums/<id>")
    enum_id, payload = create_enum(client)

    retrieved = client.get_json(f"/enums/{enum_id}")
    show("GET", retrieved)

    update_payload = {
        "enum_name": payload["enum_name"],
        "enum_reference": "Updated",
        "enum_notes": "Updated notes",
        "enum_size": 16,
        "enum_endianness": "big",
    }
    updated = client.put_json(f"/enums/{enum_id}", update_payload, expected=204)
    show("PUT", updated)

    retrieved_after = client.get_json(f"/enums/{enum_id}")
    show("GET after update", retrieved_after)

    delete_enum(client, enum_id)
    missing = client.request("GET", f"/enums/{enum_id}", expected=404)
    show("After delete", missing.json())


def demo_enums_enumvalues(base_url: str) -> None:
    client = DemoClient(base_url)
    section("GET/POST /enums/<id>/enumvalues")
    enum_id, _ = create_enum(client)

    before = client.get_json(f"/enums/{enum_id}/enumvalues")
    show("Before", before)

    value_id, payload = create_enum_value(client, enum_id)
    show("POST payload", payload)

    after = client.get_json(f"/enums/{enum_id}/enumvalues")
    show("After", after)

    delete_enum_value(client, value_id)
    delete_enum(client, enum_id)


def demo_enumvalues_root(base_url: str) -> None:
    client = DemoClient(base_url)
    section("GET/POST /enumvalues")
    enum_id, _ = create_enum(client)

    before = client.get_json("/enumvalues")
    show("Before", before)

    payload = create_enum_value_payload()
    payload["enum_id"] = enum_id
    created = client.post_json("/enumvalues", payload, expected=201)
    show("POST", created)

    after = client.get_json("/enumvalues")
    show("After", after)

    delete_enum_value(client, created["enum_field_id"])
    delete_enum(client, enum_id)


def demo_enumvalues_item(base_url: str) -> None:
    client = DemoClient(base_url)
    section("GET/PUT/DELETE /enumvalues/<id>")
    enum_id, _ = create_enum(client)
    value_id, payload = create_enum_value(client, enum_id)

    retrieved = client.get_json(f"/enumvalues/{value_id}")
    show("GET", retrieved)

    update_payload = {
        "enum_field_name": payload["enum_field_name"],
        "enum_field_value": "2",
        "enum_log_value": "ENUM_TWO",
        "enum_field_note": "Updated",
    }
    updated = client.put_json(f"/enumvalues/{value_id}", update_payload, expected=204)
    show("PUT", updated)

    retrieved_after = client.get_json(f"/enumvalues/{value_id}")
    show("GET after update", retrieved_after)

    delete_enum_value(client, value_id)
    delete_enum(client, enum_id)
    missing = client.request("GET", f"/enumvalues/{value_id}", expected=404)
    show("After delete", missing.json())


def demo_enums_values_alias(base_url: str) -> None:
    client = DemoClient(base_url)
    section("GET/POST /enums/<id>/values (alias)")
    enum_id, _ = create_enum(client)

    before = client.get_json(f"/enums/{enum_id}/values")
    show("Before", before)

    payload = create_enum_value_payload()
    created = client.post_json(f"/enums/{enum_id}/values", payload, expected=201)
    show("POST", created)

    after = client.get_json(f"/enums/{enum_id}/values")
    show("After", after)

    delete_enum_value(client, created["enum_field_id"])
    delete_enum(client, enum_id)


def demo_enums_values_bulk(base_url: str) -> None:
    client = DemoClient(base_url)
    section("POST /enums/<id>/values/bulk")
    enum_id, _ = create_enum(client)

    values = [create_enum_value_payload(), create_enum_value_payload()]
    created = client.post_json(f"/enums/{enum_id}/values/bulk", {"values": values}, expected=201)
    show("POST", created)

    after = client.get_json(f"/enums/{enum_id}/values")
    show("After", after)

    for val in after["enums"]:
        delete_enum_value(client, val["enum_field_id"])
    delete_enum(client, enum_id)


def demo_config_enums_root(base_url: str) -> None:
    client = DemoClient(base_url)
    section("GET/POST /configurations/<parser_name>/enums")
    config_name, _ = create_configuration(client)

    before = client.get_json(f"/configurations/{config_name}/enums")
    show("Before", before)

    enum_id, payload = create_config_enum(client, config_name)
    show("POST payload", payload)

    after = client.get_json(f"/configurations/{config_name}/enums")
    show("After", after)

    delete_enum(client, enum_id)
    delete_parser(client, config_name)
    delete_configuration(client, config_name)


def demo_config_enums_values(base_url: str) -> None:
    client = DemoClient(base_url)
    section("GET/POST /configurations/<parser_name>/enums/<id>/values")
    config_name, _ = create_configuration(client)

    enum_id, _ = create_config_enum(client, config_name)

    before = client.get_json(f"/configurations/{config_name}/enums/{enum_id}/values")
    show("Before", before)

    payload = create_enum_value_payload()
    created = client.post_json(f"/configurations/{config_name}/enums/{enum_id}/values", payload, expected=201)
    show("POST", created)

    after = client.get_json(f"/configurations/{config_name}/enums/{enum_id}/values")
    show("After", after)

    client.delete(f"/configurations/{config_name}/enums/{enum_id}/values/{created['enum_field_id']}", expected=204)
    delete_enum(client, enum_id)
    delete_parser(client, config_name)
    delete_configuration(client, config_name)


def demo_config_enums_values_bulk(base_url: str) -> None:
    client = DemoClient(base_url)
    section("POST /configurations/<parser_name>/enums/<id>/values/bulk")
    config_name, _ = create_configuration(client)

    enum_id, _ = create_config_enum(client, config_name)

    values = [create_enum_value_payload(), create_enum_value_payload()]
    created = client.post_json(
        f"/configurations/{config_name}/enums/{enum_id}/values/bulk",
        {"values": values},
        expected=201,
    )
    show("POST", created)

    after = client.get_json(f"/configurations/{config_name}/enums/{enum_id}/values")
    show("After", after)

    for val in after["enums"]:
        client.delete(f"/configurations/{config_name}/enums/{enum_id}/values/{val['enum_field_id']}", expected=204)
    delete_enum(client, enum_id)
    delete_parser(client, config_name)
    delete_configuration(client, config_name)


def demo_config_enums_values_item(base_url: str) -> None:
    client = DemoClient(base_url)
    section("GET/PUT/DELETE /configurations/<parser_name>/enums/<id>/values/<value_id>")
    config_name, _ = create_configuration(client)

    enum_id, _ = create_config_enum(client, config_name)
    value_id, payload = create_enum_value(client, enum_id)

    retrieved = client.get_json(f"/configurations/{config_name}/enums/{enum_id}/values/{value_id}")
    show("GET", retrieved)

    update_payload = {
        "enum_field_name": payload["enum_field_name"],
        "enum_field_value": "9",
        "enum_log_value": "ENUM_NINE",
        "enum_field_note": "Updated",
    }
    updated = client.put_json(
        f"/configurations/{config_name}/enums/{enum_id}/values/{value_id}",
        update_payload,
        expected=200,
    )
    show("PUT", updated)

    retrieved_after = client.get_json(f"/configurations/{config_name}/enums/{enum_id}/values/{value_id}")
    show("GET after update", retrieved_after)

    client.delete(f"/configurations/{config_name}/enums/{enum_id}/values/{value_id}", expected=204)
    missing = client.request(
        "GET",
        f"/configurations/{config_name}/enums/{enum_id}/values/{value_id}",
        expected=404,
    )
    show("After delete", DemoClient._safe_json(missing))
    delete_enum(client, enum_id)
    delete_parser(client, config_name)
    delete_configuration(client, config_name)


def demo_enums_download(base_url: str) -> None:
    client = DemoClient(base_url)
    section("GET /enums/download")
    enum_id, _ = create_enum(client)

    response = client.request("GET", "/enums/download", expected=200)
    log(f"Status: {response.status_code}")
    log(f"Bytes: {len(response.content)}")

    delete_enum(client, enum_id)


def demo_config_enums_download(base_url: str) -> None:
    client = DemoClient(base_url)
    section("GET /configurations/<parser_name>/enums/download")
    config_name, _ = create_configuration(client)
    enum_id, _ = create_config_enum(client, config_name)

    response = client.request("GET", f"/configurations/{config_name}/enums/download", expected=200)
    log(f"Status: {response.status_code}")
    log(f"Bytes: {len(response.content)}")

    delete_enum(client, enum_id)
    delete_parser(client, config_name)
    delete_configuration(client, config_name)


def demo_bitfields_root(base_url: str) -> None:
    client = DemoClient(base_url)
    section("GET/POST /bitfields")
    before = client.get_json("/bitfields")
    show("Before", before)

    bitfield_id, payload = create_bitfield(client)
    show("POST payload", payload)

    after = client.get_json("/bitfields")
    show("After", after)

    delete_bitfield(client, bitfield_id)


def demo_bitfields_item(base_url: str) -> None:
    client = DemoClient(base_url)
    section("GET/PUT/DELETE /bitfields/<id>")
    bitfield_id, payload = create_bitfield(client)

    retrieved = client.get_json(f"/bitfields/{bitfield_id}")
    show("GET", retrieved)

    update_payload = {
        "bitfield_name": payload["bitfield_name"],
        "bitfield_reference": "Updated",
        "bitfield_note": "Updated",
        "bitfield_size": 16,
        "bitfield_endianness": "big",
    }
    updated = client.put_json(f"/bitfields/{bitfield_id}", update_payload, expected=204)
    show("PUT", updated)

    retrieved_after = client.get_json(f"/bitfields/{bitfield_id}")
    show("GET after update", retrieved_after)

    delete_bitfield(client, bitfield_id)
    missing = client.request("GET", f"/bitfields/{bitfield_id}", expected=404)
    show("After delete", missing.json())


def demo_config_bitfields_root(base_url: str) -> None:
    client = DemoClient(base_url)
    section("GET/POST /parsers/<parser_name>/bitfields")
    parser_name, _, _ = create_parser_with_configuration(client)

    before = client.get_json(f"/parsers/{parser_name}/bitfields")
    show("Before", before)

    bitfield_id, payload = create_config_bitfield(client, parser_name)
    show("POST payload", payload)

    after = client.get_json(f"/parsers/{parser_name}/bitfields")
    show("After", after)

    delete_bitfield(client, bitfield_id)
    delete_parser(client, parser_name)
    delete_configuration(client, parser_name)


def demo_bitfield_fields_root(base_url: str) -> None:
    client = DemoClient(base_url)
    section("GET/POST /bitfields/<bitfield_id>/bitfield_fields")
    bitfield_id, _ = create_bitfield(client)

    before = client.get_json(f"/bitfields/{bitfield_id}/bitfield_fields")
    show("Before", before)

    field_id, payload = create_bitfield_field(client, bitfield_id)
    show("POST payload", payload)

    after = client.get_json(f"/bitfields/{bitfield_id}/bitfield_fields")
    show("After", after)

    delete_bitfield_field(client, field_id)
    delete_bitfield(client, bitfield_id)


def demo_bitfield_fields_item(base_url: str) -> None:
    client = DemoClient(base_url)
    section("PUT/DELETE /bitfield_fields/<field_id>")
    bitfield_id, _ = create_bitfield(client)
    field_id, _ = create_bitfield_field(client, bitfield_id)

    update_payload = create_bitfield_field_payload()
    update_payload["bitfield_field_name"] = "UpdatedField"
    updated = client.put_json(f"/bitfield_fields/{field_id}", update_payload, expected=204)
    show("PUT", updated)

    after = client.get_json(f"/bitfields/{bitfield_id}/bitfield_fields")
    show("Fields after update", after)

    delete_bitfield_field(client, field_id)
    after_delete = client.get_json(f"/bitfields/{bitfield_id}/bitfield_fields")
    show("After delete", after_delete)
    delete_bitfield(client, bitfield_id)


def demo_config_bitfield_fields_root(base_url: str) -> None:
    client = DemoClient(base_url)
    section("GET/POST /bitfields/<id>/bitfield_fields (parser-owned)")
    parser_name, _, _ = create_parser_with_configuration(client)
    bitfield_id, _ = create_config_bitfield(client, parser_name)

    before = client.get_json(f"/bitfields/{bitfield_id}/bitfield_fields")
    show("Before", before)

    payload = create_bitfield_field_payload()
    created = client.post_json(f"/bitfields/{bitfield_id}/bitfield_fields", payload, expected=201)
    show("POST", created)

    after = client.get_json(f"/bitfields/{bitfield_id}/bitfield_fields")
    show("After", after)

    delete_bitfield_field(client, created["bitfield_field_id"])
    delete_bitfield(client, bitfield_id)
    delete_parser(client, parser_name)
    delete_configuration(client, parser_name)


def demo_config_bitfield_fields_item(base_url: str) -> None:
    client = DemoClient(base_url)
    section("GET/PUT/DELETE /bitfield_fields/<field_id> (parser-owned)")
    parser_name, _, _ = create_parser_with_configuration(client)
    bitfield_id, _ = create_config_bitfield(client, parser_name)
    field_id, _ = create_bitfield_field(client, bitfield_id)

    retrieved = client.get_json(f"/bitfield_fields/{field_id}")
    show("GET", retrieved)

    update_payload = create_bitfield_field_payload()
    update_payload["bitfield_field_name"] = "UpdatedField"
    updated = client.put_json(f"/bitfield_fields/{field_id}", update_payload, expected=204)
    show("PUT", updated)

    retrieved_after = client.get_json(f"/bitfield_fields/{field_id}")
    show("GET after update", retrieved_after)

    delete_bitfield_field(client, field_id)
    after_delete = client.get_json(f"/bitfields/{bitfield_id}/bitfield_fields")
    show("After delete", after_delete)
    delete_bitfield(client, bitfield_id)
    delete_parser(client, parser_name)
    delete_configuration(client, parser_name)


def demo_bitfields_download(base_url: str) -> None:
    client = DemoClient(base_url)
    section("GET /bitfields/download")
    bitfield_id, _ = create_bitfield(client)

    response = client.request("GET", "/bitfields/download", expected=200)
    log(f"Status: {response.status_code}")
    log(f"Bytes: {len(response.content)}")

    delete_bitfield(client, bitfield_id)


def demo_objects_root(base_url: str) -> None:
    client = DemoClient(base_url)
    section("GET/POST /objects")
    before = client.get_json("/objects")
    show("Before", before)

    _, object_id, payload = create_object(client)
    show("POST payload", payload)

    after = client.get_json("/objects")
    show("After", after)

    delete_object(client, object_id)


def demo_objects_item(base_url: str) -> None:
    client = DemoClient(base_url)
    section("GET/PUT/DELETE /objects/<id>")
    _, object_id, payload = create_object(client)

    retrieved = client.get_json(f"/objects/{object_id}")
    show("GET", retrieved)

    update_payload = {
        "object_name": payload["object_name"],
        "object_reference": "Updated",
        "object_note": "Updated",
        "log_independently": False,
        "log_with_parent": True,
    }
    updated = client.put_json(f"/objects/{object_id}", update_payload, expected=204)
    show("PUT", updated)

    retrieved_after = client.get_json(f"/objects/{object_id}")
    show("GET after update", retrieved_after)

    delete_object(client, object_id)
    missing = client.request("GET", f"/objects/{object_id}", expected=404)
    show("After delete", missing.json())


def demo_config_objects_root(base_url: str) -> None:
    client = DemoClient(base_url)
    section("GET/POST /parsers/<parser_name>/objects")
    parser_name, _, _ = create_parser_with_configuration(client)

    before = client.get_json(f"/parsers/{parser_name}/objects")
    show("Before", before)

    name, object_id, payload = create_config_object(client, parser_name)
    show("POST payload", payload)

    after = client.get_json(f"/parsers/{parser_name}/objects")
    show("After", after)

    delete_object(client, object_id)
    delete_parser(client, parser_name)
    delete_configuration(client, parser_name)


def demo_objects_download(base_url: str) -> None:
    client = DemoClient(base_url)
    section("GET /objects/download")
    _, object_id, _ = create_object(client)

    response = client.request("GET", "/objects/download", expected=200)
    log(f"Status: {response.status_code}")
    log(f"Bytes: {len(response.content)}")

    delete_object(client, object_id)


def demo_config_objects_download(base_url: str) -> None:
    client = DemoClient(base_url)
    section("GET /configurations/<parser_name>/objects/download")
    parser_name, _, _ = create_parser_with_configuration(client)
    name, object_id, _ = create_config_object(client, parser_name)

    response = client.request("GET", f"/configurations/{parser_name}/objects/download", expected=200)
    log(f"Status: {response.status_code}")
    log(f"Bytes: {len(response.content)}")

    delete_object(client, object_id)
    delete_parser(client, parser_name)
    delete_configuration(client, parser_name)


def demo_object_fields_root(base_url: str) -> None:
    client = DemoClient(base_url)
    section("GET/POST /objects/<object_id>/fields")
    _, object_id, _ = create_object(client)

    before = client.get_json(f"/objects/{object_id}")
    show("Before", before)

    field_id, payload = create_object_field(client, object_id)
    show("POST payload", payload)

    after = client.get_json(f"/objects/{object_id}")
    show("After", after)

    delete_object_field(client, field_id)
    after_delete = client.get_json(f"/objects/{object_id}")
    show("After delete", after_delete)
    delete_object(client, object_id)


def demo_object_fields_bulk(base_url: str) -> None:
    client = DemoClient(base_url)
    section("POST /objects/<object_id>/fields/bulk")
    _, object_id, _ = create_object(client)

    fields = [create_object_field_payload(), create_object_field_payload()]
    created = client.post_json(f"/objects/{object_id}/fields/bulk", {"fields": fields}, expected=201)
    show("POST", created)

    after = client.get_json(f"/objects/{object_id}")
    show("After", after)

    for field_id in created["ids"]:
        delete_object_field(client, field_id)
    delete_object(client, object_id)


def demo_object_fields_item(base_url: str) -> None:
    client = DemoClient(base_url)
    section("PUT/DELETE /object_fields/<field_id>")
    _, object_id, _ = create_object(client)
    field_id, _ = create_object_field(client, object_id)

    update_payload = create_object_field_payload()
    update_payload["object_field_name"] = "UpdatedField"
    updated = client.put_json(f"/object_fields/{field_id}", update_payload, expected=204)
    show("PUT", updated)

    after = client.get_json(f"/objects/{object_id}")
    show("After", after)

    delete_object_field(client, field_id)
    delete_object(client, object_id)


def demo_object_dependencies_root(base_url: str) -> None:
    client = DemoClient(base_url)
    section("POST /objects/<object_id>/dependencies")
    _, object_id, _ = create_object(client)

    before = client.get_json(f"/objects/{object_id}")
    show("Before", before)

    dep_id, payload = create_object_dependency(client, object_id)
    show("POST payload", payload)

    after = client.get_json(f"/objects/{object_id}")
    show("After", after)

    delete_object(client, object_id)


def demo_config_object_fields_root(base_url: str) -> None:
    client = DemoClient(base_url)
    section("GET/POST /object_fields")

    before = client.get_json("/object_fields")
    show("Before", before)

    payload = create_object_field_payload()
    created = client.post_json("/object_fields", payload, expected=201)
    show("POST", created)

    after = client.get_json("/object_fields")
    show("After", after)

    delete_object_field(client, created["object_field_id"])


def demo_config_object_fields_bulk(base_url: str) -> None:
    client = DemoClient(base_url)
    section("PUT/DELETE /objects/<object_id>/fields (associate/disassociate)")
    _, object_id, _ = create_object(client)

    field_payload = create_object_field_payload()
    created = client.post_json("/object_fields", field_payload, expected=201)
    field_id = created["object_field_id"]
    show("POST field", created)

    associate = client.put_json(
        f"/objects/{object_id}/fields",
        {"object_field_id": field_id},
        expected=204,
    )
    show("PUT associate", associate)

    after = client.get_json(f"/objects/{object_id}/fields")
    show("After association", after)

    disassociate = client.request(
        "DELETE",
        f"/objects/{object_id}/fields",
        json_body={"object_field_id": field_id},
        expected=204,
    )
    show("DELETE disassociate", disassociate.text)

    after_delete = client.get_json(f"/objects/{object_id}/fields")
    show("After disassociate", after_delete)

    delete_object_field(client, field_id)
    delete_object(client, object_id)


def demo_config_object_fields_item(base_url: str) -> None:
    client = DemoClient(base_url)
    section("GET/POST/PUT/DELETE /object_fields/<field_id>/inputs")
    _, object_id, _ = create_object(client)
    field_id, _ = create_object_field(client, object_id)

    before = client.get_json(f"/object_fields/{field_id}/inputs")
    show("Before", before)

    created_input = client.post_json(
        f"/object_fields/{field_id}/inputs",
        {"source": "field", "is_additional": False},
        expected=201,
    )
    show("POST", created_input)

    after = client.get_json(f"/object_fields/{field_id}/inputs")
    show("After", after)

    global_input = client.post_json(
        "/inputs",
        {"source": "global", "is_additional": True},
        expected=201,
    )
    show("POST /inputs", global_input)

    associate = client.put_json(
        f"/object_fields/{field_id}/inputs",
        {"input_id": global_input["input_id"]},
        expected=204,
    )
    show("PUT associate", associate)

    after_assoc = client.get_json(f"/object_fields/{field_id}/inputs")
    show("After associate", after_assoc)

    client.request(
        "DELETE",
        f"/object_fields/{field_id}/inputs",
        json_body={"input_id": global_input["input_id"]},
        expected=204,
    )
    after_disassoc = client.get_json(f"/object_fields/{field_id}/inputs")
    show("After disassociate", after_disassoc)

    delete_input = client.request("DELETE", f"/inputs/{global_input['input_id']}", expected=200)
    show("DELETE /inputs", delete_input.json())

    delete_object_field(client, field_id)
    delete_object(client, object_id)


def demo_until_conditionals_item(base_url: str) -> None:
    client = DemoClient(base_url)
    section("GET/POST/PUT/DELETE /object_fields/<field_id>/until_conditionals")
    _, object_id, _ = create_object(client)
    field_id, _ = create_object_field(client, object_id)

    before = client.get_json(f"/object_fields/{field_id}/until_conditionals")
    show("Before", before)

    until_id, payload = create_until_conditional(client, field_id)
    show("POST payload", payload)

    after = client.get_json(f"/object_fields/{field_id}/until_conditionals")
    show("After", after)

    global_payload = create_until_conditional_payload()
    global_created = client.post_json("/until_conditionals", global_payload, expected=201)
    show("POST /until_conditionals", global_created)

    global_get = client.get_json(f"/until_conditionals/{global_created['until_conditional_id']}")
    show("GET /until_conditionals/<id>", global_get)

    client.put_json(
        f"/until_conditionals/{global_created['until_conditional_id']}",
        {"minus": global_payload["minus"] + 1},
        expected=204,
    )
    global_after = client.get_json(f"/until_conditionals/{global_created['until_conditional_id']}")
    show("After update", global_after)

    client.put_json(
        f"/object_fields/{field_id}/until_conditionals",
        {"until_conditional_id": global_created["until_conditional_id"]},
        expected=204,
    )
    after_assoc = client.get_json(f"/object_fields/{field_id}/until_conditionals")
    show("After associate", after_assoc)

    client.request(
        "DELETE",
        f"/object_fields/{field_id}/until_conditionals",
        json_body={"until_conditional_id": global_created["until_conditional_id"]},
        expected=204,
    )
    after_disassoc = client.get_json(f"/object_fields/{field_id}/until_conditionals")
    show("After disassociate", after_disassoc)

    delete_global = client.request(
        "DELETE",
        f"/until_conditionals/{global_created['until_conditional_id']}",
        expected=200,
    )
    show("DELETE /until_conditionals", delete_global.json())

    delete_created = client.request("DELETE", f"/until_conditionals/{until_id}", expected=200)
    show("DELETE created", delete_created.json())

    delete_object_field(client, field_id)
    delete_object(client, object_id)


def demo_conditional_fields_item(base_url: str) -> None:
    client = DemoClient(base_url)
    section("GET/POST/PUT/DELETE /object_fields/<field_id>/conditional_fields")
    _, object_id, _ = create_object(client)
    field_id, _ = create_object_field(client, object_id)

    before = client.get_json(f"/object_fields/{field_id}/conditional_fields")
    show("Before", before)

    tuple_created = client.post_json(
        "/conditional_tuples",
        create_conditional_tuple_payload(),
        expected=201,
    )
    tuple_id = tuple_created["tuple_id"]
    show("POST /conditional_tuples", tuple_created)

    conditional_id, payload = create_conditional_field(client, field_id, [tuple_id])
    show("POST payload", payload)

    after = client.get_json(f"/object_fields/{field_id}/conditional_fields")
    show("After", after)

    conditional_get = client.get_json(f"/conditional_fields/{conditional_id}")
    show("GET /conditional_fields/<id>", conditional_get)

    client.put_json(
        f"/conditional_fields/{conditional_id}",
        {"conditional_and": False, "conditional_or": True},
        expected=204,
    )
    updated = client.get_json(f"/conditional_fields/{conditional_id}")
    show("After update", updated)

    global_created = client.post_json(
        "/conditional_fields",
        create_conditional_field_payload(),
        expected=201,
    )
    show("POST /conditional_fields", global_created)

    client.put_json(
        f"/object_fields/{field_id}/conditional_fields",
        {"conditional_field_id": global_created["conditional_field_id"]},
        expected=204,
    )
    after_assoc = client.get_json(f"/object_fields/{field_id}/conditional_fields")
    show("After associate", after_assoc)

    client.request(
        "DELETE",
        f"/object_fields/{field_id}/conditional_fields",
        json_body={"conditional_field_id": global_created["conditional_field_id"]},
        expected=204,
    )
    after_disassoc = client.get_json(f"/object_fields/{field_id}/conditional_fields")
    show("After disassociate", after_disassoc)

    delete_global = client.request(
        "DELETE",
        f"/conditional_fields/{global_created['conditional_field_id']}",
        expected=200,
    )
    show("DELETE /conditional_fields", delete_global.json())

    delete_conditional = client.request(
        "DELETE",
        f"/conditional_fields/{conditional_id}",
        expected=200,
    )
    show("DELETE created", delete_conditional.json())

    delete_object_field(client, field_id)
    delete_object(client, object_id)


def demo_conditional_tuples_item(base_url: str) -> None:
    client = DemoClient(base_url)
    section("GET/POST/PUT/DELETE /conditional_fields/<id>/conditional_tuples")
    _, object_id, _ = create_object(client)
    field_id, _ = create_object_field(client, object_id)
    conditional_id, _ = create_conditional_field(client, field_id)

    before = client.get_json(f"/conditional_fields/{conditional_id}/conditional_tuples")
    show("Before", before)

    tuple_id, payload = create_conditional_tuple(client, conditional_id)
    show("POST payload", payload)

    after = client.get_json(f"/conditional_fields/{conditional_id}/conditional_tuples")
    show("After", after)

    global_tuple = client.post_json(
        "/conditional_tuples",
        {"indicator": "other", "operator": "!=", "value": 2},
        expected=201,
    )
    show("POST /conditional_tuples", global_tuple)

    client.put_json(
        f"/conditional_fields/{conditional_id}/conditional_tuples",
        {"tuple_id": global_tuple["tuple_id"]},
        expected=204,
    )
    after_assoc = client.get_json(f"/conditional_fields/{conditional_id}/conditional_tuples")
    show("After associate", after_assoc)

    client.request(
        "DELETE",
        f"/conditional_fields/{conditional_id}/conditional_tuples",
        json_body={"tuple_id": global_tuple["tuple_id"]},
        expected=204,
    )
    after_disassoc = client.get_json(f"/conditional_fields/{conditional_id}/conditional_tuples")
    show("After disassociate", after_disassoc)

    tuple_get = client.get_json(f"/conditional_tuples/{global_tuple['tuple_id']}")
    show("GET /conditional_tuples/<id>", tuple_get)

    client.put_json(
        f"/conditional_tuples/{global_tuple['tuple_id']}",
        {"indicator": "updated", "operator": "==", "value": 3},
        expected=204,
    )
    tuple_after = client.get_json(f"/conditional_tuples/{global_tuple['tuple_id']}")
    show("After update", tuple_after)

    delete_global = client.request(
        "DELETE",
        f"/conditional_tuples/{global_tuple['tuple_id']}",
        expected=200,
    )
    show("DELETE /conditional_tuples", delete_global.json())

    delete_created = client.request("DELETE", f"/conditional_tuples/{tuple_id}", expected=200)
    show("DELETE created", delete_created.json())

    delete_conditional = client.request("DELETE", f"/conditional_fields/{conditional_id}", expected=200)
    show("DELETE conditional field", delete_conditional.json())

    delete_object_field(client, field_id)
    delete_object(client, object_id)


def demo_switches_root(base_url: str) -> None:
    client = DemoClient(base_url)
    section("GET /switches")
    before = client.get_json("/switches")
    show("Before", before)

    name, object_id, _ = create_object(client)
    switch_id, _ = create_switch(client, object_id)

    after = client.get_json("/switches")
    show("After", after)

    delete_switch(client, switch_id)
    delete_object(client, object_id)


def demo_switches_download(base_url: str) -> None:
    client = DemoClient(base_url)
    section("GET /switches/download")
    name, object_id, _ = create_object(client)
    switch_id, _ = create_switch(client, object_id)

    response = client.request("GET", "/switches/download", expected=200)
    log(f"Status: {response.status_code}")
    log(f"Bytes: {len(response.content)}")

    delete_switch(client, switch_id)
    delete_object(client, object_id)


def demo_object_switches_root(base_url: str) -> None:
    client = DemoClient(base_url)
    section("GET/POST /objects/<object_id>/switches")
    name, object_id, _ = create_object(client)

    before = client.get_json(f"/objects/{object_id}/switches")
    show("Before", before)

    switch_id, payload = create_switch(client, object_id)
    show("POST payload", payload)

    after = client.get_json(f"/objects/{object_id}/switches")
    show("After", after)

    delete_switch(client, switch_id)
    delete_object(client, object_id)


def demo_switches_item(base_url: str) -> None:
    client = DemoClient(base_url)
    section("GET/PUT/DELETE /switches/<switch_id>")
    name, object_id, _ = create_object(client)
    switch_id, _ = create_switch(client, object_id)

    retrieved = client.get_json(f"/switches/{switch_id}")
    show("GET", retrieved)

    update_payload = {"name": "UpdatedSwitch"}
    updated = client.put_json(f"/switches/{switch_id}", update_payload, expected=200)
    show("PUT", updated)

    retrieved_after = client.get_json(f"/switches/{switch_id}")
    show("GET after update", retrieved_after)

    delete_switch(client, switch_id)
    delete_object(client, object_id)

    missing = client.request("GET", f"/switches/{switch_id}", expected=404)
    show("After delete", missing.json())


def demo_switch_dependencies_root(base_url: str) -> None:
    client = DemoClient(base_url)
    section("GET/POST /switches/<switch_id>/dependencies")
    name, object_id, _ = create_object(client)
    switch_id, _ = create_switch(client, object_id)

    before = client.get_json(f"/switches/{switch_id}/dependencies")
    show("Before", before)

    dep_id, payload = create_switch_dependency(client, switch_id)
    show("POST payload", payload)

    after = client.get_json(f"/switches/{switch_id}/dependencies")
    show("After", after)

    delete_switch_dependency(client, dep_id)
    delete_switch(client, switch_id)
    delete_object(client, object_id)


def demo_switch_dependencies_item(base_url: str) -> None:
    client = DemoClient(base_url)
    section("DELETE /switch-dependencies/<dep_id>")
    name, object_id, _ = create_object(client)
    switch_id, _ = create_switch(client, object_id)
    dep_id, _ = create_switch_dependency(client, switch_id)

    delete_switch_dependency(client, dep_id)
    after = client.get_json(f"/switches/{switch_id}/dependencies")
    show("After delete", after)

    delete_switch(client, switch_id)
    delete_object(client, object_id)


def demo_switch_options_root(base_url: str) -> None:
    client = DemoClient(base_url)
    section("GET/POST /switches/<switch_id>/options")
    name, object_id, _ = create_object(client)
    switch_id, _ = create_switch(client, object_id)

    before = client.get_json(f"/switches/{switch_id}/options")
    show("Before", before)

    option_id, payload = create_switch_option(client, switch_id)
    show("POST payload", payload)

    after = client.get_json(f"/switches/{switch_id}/options")
    show("After", after)

    delete_switch_option(client, option_id)
    delete_switch(client, switch_id)
    delete_object(client, object_id)


def demo_switch_options_item(base_url: str) -> None:
    client = DemoClient(base_url)
    section("DELETE /switch-options/<option_id>")
    name, object_id, _ = create_object(client)
    switch_id, _ = create_switch(client, object_id)
    option_id, _ = create_switch_option(client, switch_id)

    delete_switch_option(client, option_id)
    after = client.get_json(f"/switches/{switch_id}/options")
    show("After delete", after)

    delete_switch(client, switch_id)
    delete_object(client, object_id)


def demo_config_object_switches_root(base_url: str) -> None:
    client = DemoClient(base_url)
    section("GET/POST /configurations/<parser_name>/objects/<object_id>/switches")
    parser_name, _, _ = create_parser_with_configuration(client)
    name, object_id, _ = create_config_object(client, parser_name)

    before = client.get_json(f"/configurations/{parser_name}/objects/{object_id}/switches")
    show("Before", before)

    switch_id, payload = create_scoped_switch(client, parser_name, object_id)
    show("POST payload", payload)

    after = client.get_json(f"/configurations/{parser_name}/objects/{object_id}/switches")
    show("After", after)

    delete_switch(client, switch_id)
    delete_object(client, object_id)
    delete_parser(client, parser_name)
    delete_configuration(client, parser_name)


def demo_config_switch_dependencies_root(base_url: str) -> None:
    client = DemoClient(base_url)
    section("GET/POST /configurations/<parser_name>/objects/<object_id>/switches/<switch_id>/dependencies")
    parser_name, _, _ = create_parser_with_configuration(client)
    name, object_id, _ = create_config_object(client, parser_name)
    switch_id, _ = create_scoped_switch(client, parser_name, object_id)

    before = client.get_json(
        f"/configurations/{parser_name}/objects/{object_id}/switches/{switch_id}/dependencies"
    )
    show("Before", before)

    payload = create_switch_dependency_payload()
    created = client.post_json(
        f"/configurations/{parser_name}/objects/{object_id}/switches/{switch_id}/dependencies",
        payload,
        expected=201,
    )
    show("POST", created)

    after = client.get_json(
        f"/configurations/{parser_name}/objects/{object_id}/switches/{switch_id}/dependencies"
    )
    show("After", after)

    delete_switch_dependency(client, created["id"])
    delete_switch(client, switch_id)
    delete_object(client, object_id)
    delete_parser(client, parser_name)
    delete_configuration(client, parser_name)


def demo_config_switch_options_root(base_url: str) -> None:
    client = DemoClient(base_url)
    section("GET/POST /configurations/<parser_name>/objects/<object_id>/switches/<switch_id>/options")
    parser_name, _, _ = create_parser_with_configuration(client)
    name, object_id, _ = create_config_object(client, parser_name)
    switch_id, _ = create_scoped_switch(client, parser_name, object_id)

    before = client.get_json(
        f"/configurations/{parser_name}/objects/{object_id}/switches/{switch_id}/options"
    )
    show("Before", before)

    payload = create_switch_option_payload()
    created = client.post_json(
        f"/configurations/{parser_name}/objects/{object_id}/switches/{switch_id}/options",
        payload,
        expected=201,
    )
    show("POST", created)

    after = client.get_json(
        f"/configurations/{parser_name}/objects/{object_id}/switches/{switch_id}/options"
    )
    show("After", after)

    delete_switch_option(client, created["id"])
    delete_switch(client, switch_id)
    delete_object(client, object_id)
    delete_parser(client, parser_name)
    delete_configuration(client, parser_name)


ENDPOINTS: Dict[str, EndpointFn] = {
    "root_index": demo_root_index,
    "root_health": demo_root_health,
    "root_export_data": demo_root_export_data,
    "parsers_root": demo_parsers_root,
    "parsers_item": demo_parsers_item,
    "parsers_configuration": demo_parsers_configuration,
    "parsers_enums": demo_parsers_enums,
    "port_tuple_root": demo_port_tuple_root,
    "scopes_root": demo_scopes_root,
    "user_types_root": demo_user_types_root,
    "copyright_root": demo_copyright_root,
    "config_port_tuple": demo_config_port_tuple,
    "config_scope": demo_config_scope,
    "config_user_types": demo_config_user_types,
    "config_copyright": demo_config_copyright,
    "configurations_root": demo_configurations_root,
    "configurations_item": demo_configurations_item,
    "configurations_download": demo_configurations_download,
    "porttuples_root": demo_porttuples_root,
    "porttuples_item": demo_porttuples_item,
    "usertypes_root": demo_usertypes_root,
    "usertypes_item": demo_usertypes_item,
    "enums_root": demo_enums_root,
    "enums_item": demo_enums_item,
    "enums_enumvalues": demo_enums_enumvalues,
    "enumvalues_root": demo_enumvalues_root,
    "enumvalues_item": demo_enumvalues_item,
    "enums_values_alias": demo_enums_values_alias,
    "enums_values_bulk": demo_enums_values_bulk,
    "config_enums_root": demo_config_enums_root,
    "config_enums_values": demo_config_enums_values,
    "config_enums_values_bulk": demo_config_enums_values_bulk,
    "config_enums_values_item": demo_config_enums_values_item,
    "enums_download": demo_enums_download,
    "config_enums_download": demo_config_enums_download,
    "bitfields_root": demo_bitfields_root,
    "bitfields_item": demo_bitfields_item,
    "config_bitfields_root": demo_config_bitfields_root,
    "bitfield_fields_root": demo_bitfield_fields_root,
    "bitfield_fields_item": demo_bitfield_fields_item,
    "config_bitfield_fields_root": demo_config_bitfield_fields_root,
    "config_bitfield_fields_item": demo_config_bitfield_fields_item,
    "bitfields_download": demo_bitfields_download,
    "objects_root": demo_objects_root,
    "objects_item": demo_objects_item,
    "config_objects_root": demo_config_objects_root,
    "objects_download": demo_objects_download,
    "config_objects_download": demo_config_objects_download,
    "object_fields_root": demo_object_fields_root,
    "object_fields_bulk": demo_object_fields_bulk,
    "object_fields_item": demo_object_fields_item,
    "object_dependencies_root": demo_object_dependencies_root,
    "config_object_fields_root": demo_config_object_fields_root,
    "config_object_fields_bulk": demo_config_object_fields_bulk,
    "config_object_fields_item": demo_config_object_fields_item,
    "until_conditionals_item": demo_until_conditionals_item,
    "conditional_fields_item": demo_conditional_fields_item,
    "conditional_tuples_item": demo_conditional_tuples_item,
    "switches_root": demo_switches_root,
    "switches_download": demo_switches_download,
    "object_switches_root": demo_object_switches_root,
    "switches_item": demo_switches_item,
    "switch_dependencies_root": demo_switch_dependencies_root,
    "switch_dependencies_item": demo_switch_dependencies_item,
    "switch_options_root": demo_switch_options_root,
    "switch_options_item": demo_switch_options_item,
    "config_object_switches_root": demo_config_object_switches_root,
    "config_switch_dependencies_root": demo_config_switch_dependencies_root,
    "config_switch_options_root": demo_config_switch_options_root,
}


def run_endpoint(name: str, base_url: str | None = None) -> None:
    base_url = base_url or os.getenv("BASE_URL", "http://localhost:5000")
    if name not in ENDPOINTS:
        raise SystemExit(f"Unknown endpoint demo '{name}'")
    ENDPOINTS[name](base_url)
