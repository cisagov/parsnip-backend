#!/usr/bin/env python3
"""Seed API data used by Scalar default request examples."""

from __future__ import annotations

import argparse
import json
import time
from pathlib import Path

import requests


def uniq(prefix: str) -> str:
    return f"{prefix}_{int(time.time() * 1000)}"


def req(method: str, base: str, path: str, *, body: dict | None = None, expected: tuple[int, ...] = (200, 201, 204)) -> requests.Response:
    response = requests.request(method, base.rstrip("/") + path, json=body, timeout=20)
    if response.status_code not in expected:
        raise RuntimeError(
            f"{method} {path} failed ({response.status_code}): {response.text}"
        )
    return response


def ensure_scope(base_url: str, name: str, configuration_id: int | None = None) -> int:
    if configuration_id is None:
        response = req("GET", base_url, "/scopes")
        scopes = response.json()["scopes"]
        for scope in scopes:
            if scope["name"] == name:
                return scope["scope_id"]
        return req("POST", base_url, "/scopes", body={"name": name}).json()["scope_id"]

    response = req("GET", base_url, f"/configurations/{configuration_id}/scopes")
    scopes = response.json()["scopes"]
    for scope in scopes:
        if scope["name"] == name:
            return scope["scope_id"]

    return req(
        "POST",
        base_url,
        f"/configurations/{configuration_id}/scopes",
        body={"name": name},
    ).json()["scope_id"]


def create_seed_state(base_url: str) -> dict:
    state: dict[str, object] = {}

    parser_name = uniq("ScalarSeedParser")
    create_parser_name = uniq("ScalarCreateParser")
    create_parser_name_by_path = uniq("ScalarPathParser")
    config_create_parser_name = uniq("ScalarConfigCreateParser")
    state["seed_parser_name"] = parser_name
    state["create_parser_name"] = create_parser_name
    state["create_parser_name_by_path"] = create_parser_name_by_path
    state["config_create_parser_name"] = config_create_parser_name

    parser_resp = req(
        "POST",
        base_url,
        "/parsers",
        body={
            "parser_name": parser_name,
            "enum_ids": [],
            "object_ids": [],
            "bitfield_ids": [],
            "switch_ids": [],
        },
        expected=(201, 409),
    )
    if parser_resp.status_code == 201:
        state["parser_id"] = parser_resp.json()["parser_id"]
    else:
        lookup = req("GET", base_url, f"/parsers/{parser_name}")
        state["parser_id"] = lookup.json()["parser_id"]

    req("POST", base_url, "/parsers", body={"parser_name": config_create_parser_name}, expected=(201, 409))

    config_resp = req(
        "POST",
        base_url,
        f"/parsers/{parser_name}/configuration",
        body={
            "entry_point": "parse",
            "uses_tcp": True,
            "uses_layer_2": False,
            "uses_udp": False,
            "ethernet_protocol_number": 2048,
            "version": "1.0.0",
            "short_description": "Seed parser short description",
            "long_description": "Seed parser long description for Scalar docs generation.",
            "conversion_file": "conversion.py",
            "signature_file": "signature.py",
            "gitignore": "*.tmp",
        },
        expected=(201, 409),
    )
    if config_resp.status_code == 201:
        state["configuration_id"] = config_resp.json()["configuration_id"]
    else:
        current = req("GET", base_url, f"/parsers/{parser_name}/configuration")
        state["configuration_id"] = current.json()["configuration_id"]

    global_general_scope_id = ensure_scope(base_url, "general")
    configuration_general_scope_id = ensure_scope(base_url, "general", configuration_id=int(state["configuration_id"]))

    enum_id = req(
        "POST",
        base_url,
        "/enums",
        body={
            "enum_name": uniq("ScalarEnum"),
            "enum_reference": "RFC-TEST",
            "enum_notes": "Enum notes",
            "enum_size": 8,
            "enum_endianness": "big",
            "scope_id": global_general_scope_id,
        },
    ).json()["enum_id"]
    enum_value_id = req(
        "POST",
        base_url,
        "/enum_values",
        body={
            "enum_value_name": uniq("ScalarEnumValue"),
            "enum_value": "1",
            "enum_log_value": "ok",
            "enum_value_note": "Enum value note",
        },
    ).json()["enum_value_id"]
    req(
        "PUT",
        base_url,
        f"/enums/{enum_id}/enum_values",
        body={"enum_value_id": enum_value_id},
        expected=(204,),
    )

    bitfield_field_id = req(
        "POST",
        base_url,
        "/bitfield_fields",
        body={
            "bitfield_field_name": uniq("ScalarBitfieldField"),
            "bitfield_field_description": "Bitfield field description",
            "bitfield_field_note": "Bitfield field note",
            "bitfield_field_type": "uint",
            "bitfield_field_reference_type": "enum_ref",
            "bitfield_field_starting_bit": 0,
            "bitfield_field_ending_bit": 0,
        },
    ).json()["bitfield_field_id"]
    bitfield_id = req(
        "POST",
        base_url,
        "/bitfields",
        body={
            "bitfield_name": uniq("ScalarBitfield"),
            "bitfield_reference": "BitfieldRef",
            "bitfield_note": "Bitfield notes",
            "bitfield_size": 32,
            "bitfield_endianness": "big",
            "scope_id": global_general_scope_id,
            "bitfield_field_ids": [bitfield_field_id],
        },
    ).json()["bitfield_id"]

    object_id = req(
        "POST",
        base_url,
        "/objects",
        body={
            "object_name": uniq("ScalarObject"),
            "object_reference": "ObjectRef",
            "object_note": "Object notes",
            "log_independently": False,
            "log_with_parent": True,
            "endianness": "big",
            "scope_id": global_general_scope_id,
        },
    ).json()["object_id"]
    object_field_id = req(
        "POST",
        base_url,
        f"/objects/{object_id}/object_fields",
        body={
            "object_field_offset": 0,
            "object_field_name": uniq("ScalarObjectField"),
            "object_field_description": "Object field description",
            "object_field_type": "uint",
            "object_field_size": 8,
            "object_field_notes": "Object field notes",
            "object_field_reference_type": "enum_ref",
            "object_field_element_type": "byte",
            "object_field_reference_scope": "global",
            "object_field_endianness": "big",
        },
    ).json()["object_field_id"]

    input_id = req(
        "POST",
        base_url,
        "/inputs",
        body={"source": "scalar.seed.input", "is_additional": False, "object_field_id": object_field_id},
    ).json()["input_id"]

    conditional_field_id = req(
        "POST",
        base_url,
        "/conditional_fields",
        body={"conditional_and": True, "conditional_or": False, "object_field_id": object_field_id},
    ).json()["conditional_field_id"]

    conditional_tuple_id = req(
        "POST",
        base_url,
        "/conditional_tuples",
        body={"indicator": "seed_flag", "operator": "==", "value": 1, "conditional_field_id": conditional_field_id},
    ).json()["conditional_tuple_id"]

    until_conditional_id = req(
        "POST",
        base_url,
        "/until_conditionals",
        body={"condition_type": "size", "indicator": "length", "minus": 1, "object_field_id": object_field_id},
    ).json()["until_conditional_id"]

    switch_action_id = req(
        "POST",
        base_url,
        "/switch_actions",
        body={
            "switch_action_name": uniq("ScalarAction"),
            "switch_action_type": "uint",
            "switch_action_reference_type": "uint",
            "switch_action_scope": "global",
        },
    ).json()["switch_action_id"]

    switch_option_id = req(
        "POST",
        base_url,
        "/switch_options",
        body={"switch_option_value": "1", "action_id": switch_action_id},
    ).json()["switch_option_id"]

    switch_id = req(
        "POST",
        base_url,
        "/switches",
        body={
            "switch_name": uniq("ScalarSwitch"),
            "switch_option_ids": [switch_option_id],
            "scope_id": global_general_scope_id,
        },
    ).json()["switch_id"]

    dependency_id = req(
        "POST",
        base_url,
        "/dependencies",
        body={
            "name": uniq("scalar_dep"),
            "type": "uint",
            "size": 8,
            "reference_type": "enum_ref",
            "scope": "global",
            "description": "Dependency description",
            "notes": "Dependency notes",
            "endianness": "big",
        },
    ).json()["dependency_id"]

    port_tuple_id = req(
        "POST",
        base_url,
        "/port_tuples",
        body={"tcp_or_udp": "tcp", "number": 443, "configuration_id": state["configuration_id"]},
    ).json()["port_tuple_id"]

    scope_id = ensure_scope(
        base_url,
        uniq("scalar_scope"),
        configuration_id=int(state["configuration_id"]),
    )

    user_type_id = req(
        "POST",
        base_url,
        "/user_types",
        body={
            "type_name": uniq("scalar_user_type"),
            "function_name": "to_uint",
            "return_type": "uint",
            "configuration_id": state["configuration_id"],
        },
    ).json()["user_type_id"]

    copyright_id = req(
        "POST",
        base_url,
        "/copyright_entries",
        body={
            "copyright_holder_name": "Parsnip",
            "copyright_contact_email": "parsnip@example.com",
            "license": "Apache-2.0",
            "configuration_id": state["configuration_id"],
        },
    ).json()["copyright_id"]

    state.update(
        {
            "enum_id": enum_id,
            "enum_value_id": enum_value_id,
            "bitfield_id": bitfield_id,
            "bitfield_field_id": bitfield_field_id,
            "object_id": object_id,
            "object_field_id": object_field_id,
            "input_id": input_id,
            "conditional_field_id": conditional_field_id,
            "conditional_tuple_id": conditional_tuple_id,
            "until_conditional_id": until_conditional_id,
            "switch_action_id": switch_action_id,
            "switch_option_id": switch_option_id,
            "switch_id": switch_id,
            "dependency_id": dependency_id,
            "port_tuple_id": port_tuple_id,
            "global_general_scope_id": global_general_scope_id,
            "configuration_general_scope_id": configuration_general_scope_id,
            "scope_id": scope_id,
            "user_type_id": user_type_id,
            "copyright_id": copyright_id,
        }
    )

    # Associate core resources with parser/object/switch so disassociation routes have valid defaults.
    req("PUT", base_url, f"/parsers/{parser_name}/enums", body={"enum_id": enum_id}, expected=(204,))
    req("PUT", base_url, f"/parsers/{parser_name}/bitfields", body={"bitfield_id": bitfield_id}, expected=(204,))
    req("PUT", base_url, f"/parsers/{parser_name}/objects", body={"object_id": object_id}, expected=(204,))
    req("PUT", base_url, f"/parsers/{parser_name}/switches", body={"switch_id": switch_id}, expected=(204,))
    req("PUT", base_url, f"/switches/{switch_id}/dependencies", body={"dependency_id": dependency_id}, expected=(204,))
    req("PUT", base_url, f"/objects/{object_id}/dependencies", body={"dependency_id": dependency_id}, expected=(204,))

    return state


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Seed Scalar example IDs in API")
    parser.add_argument("--base-url", default="http://localhost:5000")
    parser.add_argument("--output", default="docs/openapi-example-state.json")
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    state = create_seed_state(args.base_url)
    output = Path(args.output)
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(json.dumps(state, indent=2) + "\n", encoding="utf-8")
    print(f"Wrote Scalar example state: {output}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
