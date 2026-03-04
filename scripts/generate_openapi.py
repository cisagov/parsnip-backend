#!/usr/bin/env python3
"""Generate an OpenAPI 3.1 spec from the Flask route map."""

from __future__ import annotations

import argparse
import json
import re
import sys
from datetime import date
from pathlib import Path
from typing import Any


ROOT_DIR = Path(__file__).resolve().parents[1]
API_DIR = ROOT_DIR / "api"

if str(API_DIR) not in sys.path:
    sys.path.insert(0, str(API_DIR))

from api import app  # noqa: E402


HTTP_METHOD_ORDER = ["get", "post", "put", "patch", "delete"]
ROUTE_METHODS = {"GET", "POST", "PUT", "PATCH", "DELETE"}


BodySpec = dict[str, Any]


PAYLOAD_PARSER_CREATE: BodySpec = {
    "required": ["parser_name"],
    "example": {
        "parser_name": "ExampleParser",
        "configuration_id": 1,
        "object_ids": [1],
        "enum_ids": [1],
        "switch_ids": [1],
        "bitfield_ids": [1],
    },
}

PAYLOAD_PARSER_CREATE_BY_PATH: BodySpec = {
    "required": [],
    "example": {
        "configuration_id": 1,
        "object_ids": [1],
        "enum_ids": [1],
        "switch_ids": [1],
        "bitfield_ids": [1],
    },
}

PAYLOAD_PARSER_UPDATE: BodySpec = {
    "required": [],
    "example": {
        "configuration_id": 1,
        "object_ids": [1, 2],
        "enum_ids": [1, 2],
        "switch_ids": [1],
        "bitfield_ids": [1],
    },
}

PAYLOAD_CONFIGURATION_CREATE: BodySpec = {
    "required": ["entry_point", "uses_tcp", "uses_layer_2", "uses_udp"],
    "example": {
        "entry_point": "parse",
        "uses_tcp": True,
        "uses_layer_2": False,
        "uses_udp": False,
        "version": "1.0.0",
        "short_description": "Sample parser configuration",
        "long_description": "Sample parser configuration with docs defaults",
        "conversion_file": "convert.py",
        "signature_file": "signature.json",
        "gitignore": "*.tmp",
        "user_type_ids": [1],
        "port_tuple_ids": [1],
    },
}

PAYLOAD_CONFIGURATION_UPDATE: BodySpec = {
    "required": [],
    "example": {
        "entry_point": "parse_message",
        "uses_tcp": True,
        "uses_layer_2": False,
        "uses_udp": False,
        "version": "1.0.1",
        "short_description": "Updated parser configuration",
        "long_description": "Updated parser configuration",
        "conversion_file": "convert_v2.py",
        "signature_file": "signature_v2.json",
        "gitignore": "*.tmp",
    },
}

PAYLOAD_ENUM_CREATE: BodySpec = {
    "required": ["enum_name", "enum_size"],
    "example": {
        "enum_name": "StatusEnum",
        "enum_size": 8,
        "enum_reference": "RFC-XYZ",
        "enum_notes": "Status mapping",
        "enum_endianness": "little",
        "enum_value_ids": [1],
    },
}

PAYLOAD_ENUM_UPDATE: BodySpec = {
    "required": [],
    "example": {
        "enum_name": "StatusEnumUpdated",
        "enum_size": 16,
        "enum_reference": "RFC-XYZ-2",
        "enum_notes": "Updated mapping",
        "enum_endianness": "little",
        "enum_value_ids": [1, 2],
    },
}

PAYLOAD_ENUM_VALUE_CREATE: BodySpec = {
    "required": ["enum_value_name", "enum_value", "enum_log_value"],
    "example": {
        "enum_value_name": "OK",
        "enum_value": "1",
        "enum_log_value": "Status OK",
        "enum_value_note": "Success state",
    },
}

PAYLOAD_ENUM_VALUE_UPDATE: BodySpec = {
    "required": [],
    "example": {
        "enum_value_name": "UPDATED_OK",
        "enum_value": "2",
        "enum_log_value": "Updated status",
        "enum_value_note": "Updated note",
    },
}

PAYLOAD_BITFIELD_CREATE: BodySpec = {
    "required": ["bitfield_name", "bitfield_size"],
    "example": {
        "bitfield_name": "HeaderFlags",
        "bitfield_size": 32,
        "bitfield_reference": "CoreSpec",
        "bitfield_note": "Header status flags",
        "bitfield_endianness": "little",
        "bitfield_field_ids": [1],
    },
}

PAYLOAD_BITFIELD_UPDATE: BodySpec = {
    "required": [],
    "example": {
        "bitfield_name": "HeaderFlagsUpdated",
        "bitfield_size": 32,
        "bitfield_reference": "CoreSpecV2",
        "bitfield_note": "Updated note",
        "bitfield_endianness": "little",
        "bitfield_field_ids": [1, 2],
    },
}

PAYLOAD_BITFIELD_FIELD_CREATE: BodySpec = {
    "required": ["bitfield_field_name", "bitfield_field_type", "bitfield_field_starting_bit"],
    "example": {
        "bitfield_field_name": "ACK",
        "bitfield_field_type": "uint",
        "bitfield_field_starting_bit": 0,
        "bitfield_field_ending_bit": 0,
        "bitfield_field_description": "Acknowledgement bit",
        "bitfield_field_note": "Set when acked",
        "bitfield_field_reference_type": "StatusEnum",
    },
}

PAYLOAD_BITFIELD_FIELD_UPDATE: BodySpec = {
    "required": [],
    "example": {
        "bitfield_field_name": "ACK_UPDATED",
        "bitfield_field_type": "uint",
        "bitfield_field_starting_bit": 0,
        "bitfield_field_ending_bit": 1,
        "bitfield_field_description": "Updated field description",
        "bitfield_field_note": "Updated note",
        "bitfield_field_reference_type": "StatusEnum",
    },
}

PAYLOAD_OBJECT_CREATE: BodySpec = {
    "required": ["object_name"],
    "example": {
        "object_name": "PacketHeader",
        "object_reference": "ObjSpec",
        "object_note": "Object note",
        "log_independently": True,
        "log_with_parent": False,
        "object_field_ids": [1],
    },
}

PAYLOAD_OBJECT_UPDATE: BodySpec = {
    "required": [],
    "example": {
        "object_name": "PacketHeaderUpdated",
        "object_reference": "ObjSpecV2",
        "object_note": "Updated object note",
        "log_independently": True,
        "log_with_parent": False,
        "object_field_ids": [1, 2],
    },
}

PAYLOAD_OBJECT_FIELD_CREATE: BodySpec = {
    "required": ["object_field_offset", "object_field_name", "object_field_type"],
    "example": {
        "object_field_offset": 0,
        "object_field_name": "flags",
        "object_field_type": "uint",
        "object_field_size": 8,
        "object_field_description": "Field description",
        "object_field_notes": "Field notes",
        "object_field_reference_type": "StatusEnum",
        "object_field_element_type": "uint8",
        "object_field_reference_scope": "general",
        "object_field_endianness": "little",
        "input_ids": [1],
        "conditional_field_ids": [1],
        "until_conditional_ids": [1],
    },
}

PAYLOAD_OBJECT_FIELD_UPDATE: BodySpec = {
    "required": [],
    "example": {
        "object_field_offset": 4,
        "object_field_name": "flags_updated",
        "object_field_type": "uint",
        "object_field_size": 16,
        "object_field_description": "Updated description",
        "object_field_notes": "Updated notes",
        "object_field_reference_type": "StatusEnum",
        "object_field_element_type": "uint16",
        "object_field_reference_scope": "general",
        "object_field_endianness": "little",
        "input_ids": [1],
        "conditional_field_ids": [1],
        "until_conditional_ids": [1],
    },
}

PAYLOAD_INPUT_CREATE: BodySpec = {
    "required": ["source", "is_additional"],
    "example": {
        "source": "header.length",
        "is_additional": False,
    },
}

PAYLOAD_INPUT_UPDATE: BodySpec = {
    "required": [],
    "example": {
        "source": "header.updated_length",
        "is_additional": True,
    },
}

PAYLOAD_CONDITIONAL_FIELD_CREATE: BodySpec = {
    "required": [],
    "example": {
        "conditional_and": True,
        "conditional_or": False,
        "conditional_tuple_ids": [1],
    },
}

PAYLOAD_CONDITIONAL_FIELD_UPDATE: BodySpec = {
    "required": [],
    "example": {
        "conditional_and": False,
        "conditional_or": True,
        "conditional_tuple_ids": [1, 2],
    },
}

PAYLOAD_CONDITIONAL_TUPLE_CREATE: BodySpec = {
    "required": ["indicator", "operator", "value"],
    "example": {
        "indicator": "flags",
        "operator": "==",
        "value": 1,
    },
}

PAYLOAD_CONDITIONAL_TUPLE_UPDATE: BodySpec = {
    "required": [],
    "example": {
        "indicator": "flags",
        "operator": "!=",
        "value": 2,
    },
}

PAYLOAD_UNTIL_CONDITIONAL_CREATE: BodySpec = {
    "required": ["condition_type", "indicator", "minus"],
    "example": {
        "condition_type": "size",
        "indicator": "length",
        "minus": 1,
    },
}

PAYLOAD_UNTIL_CONDITIONAL_UPDATE: BodySpec = {
    "required": [],
    "example": {
        "condition_type": "size",
        "indicator": "length",
        "minus": 0,
    },
}

PAYLOAD_SWITCH_CREATE: BodySpec = {
    "required": ["switch_name", "switch_option_ids"],
    "example": {
        "switch_name": "ProtocolSwitch",
        "switch_option_ids": [1],
    },
}

PAYLOAD_SWITCH_UPDATE: BodySpec = {
    "required": [],
    "example": {
        "switch_name": "ProtocolSwitchUpdated",
        "switch_option_ids": [1, 2],
    },
}

PAYLOAD_SWITCH_OPTION_CREATE: BodySpec = {
    "required": ["switch_option_value"],
    "example": {
        "switch_option_value": "1",
        "action_id": 1,
    },
}

PAYLOAD_SWITCH_OPTION_UPDATE: BodySpec = {
    "required": [],
    "example": {
        "switch_option_value": "2",
        "action_id": 1,
    },
}

PAYLOAD_SWITCH_ACTION_CREATE: BodySpec = {
    "required": [
        "switch_action_name",
        "switch_action_type",
        "switch_action_reference_type",
        "switch_action_scope",
    ],
    "example": {
        "switch_action_name": "DecodePayload",
        "switch_action_type": "object",
        "switch_action_reference_type": "PacketHeader",
        "switch_action_scope": "global",
    },
}

PAYLOAD_SWITCH_ACTION_UPDATE: BodySpec = {
    "required": [],
    "example": {
        "switch_action_name": "DecodePayloadUpdated",
        "switch_action_type": "object",
        "switch_action_reference_type": "PacketHeader",
        "switch_action_scope": "global",
    },
}

PAYLOAD_DEPENDENCY_CREATE: BodySpec = {
    "required": ["name", "type"],
    "example": {
        "name": "payload_len",
        "type": "uint",
        "size": 16,
        "reference_type": "LengthType",
        "scope": "global",
        "description": "Length dependency",
        "notes": "Used by switch/object logic",
        "endianness": "little",
    },
}

PAYLOAD_DEPENDENCY_UPDATE: BodySpec = {
    "required": [],
    "example": {
        "name": "payload_len_updated",
        "type": "uint",
        "size": 32,
        "reference_type": "LengthType",
        "scope": "global",
        "description": "Updated dependency",
        "notes": "Updated notes",
        "endianness": "little",
    },
}

PAYLOAD_PORT_TUPLE_CREATE: BodySpec = {
    "required": ["tcp_or_udp", "number"],
    "example": {
        "tcp_or_udp": "tcp",
        "number": 443,
        "configuration_id": 1,
    },
}

PAYLOAD_PORT_TUPLE_UPDATE: BodySpec = {
    "required": [],
    "example": {
        "tcp_or_udp": "udp",
        "number": 53,
    },
}

PAYLOAD_SCOPE_CREATE: BodySpec = {
    "required": ["name"],
    "example": {
        "name": "packet_scope",
        "configuration_id": 1,
    },
}

PAYLOAD_SCOPE_UPDATE: BodySpec = {
    "required": [],
    "example": {
        "name": "packet_scope_updated",
    },
}

PAYLOAD_USER_TYPE_CREATE: BodySpec = {
    "required": ["type_name"],
    "example": {
        "type_name": "user_uint",
        "function_name": "to_uint",
        "return_type": "uint",
        "configuration_id": 1,
    },
}

PAYLOAD_USER_TYPE_UPDATE: BodySpec = {
    "required": [],
    "example": {
        "type_name": "user_uint_updated",
        "function_name": "to_uint_v2",
        "return_type": "uint",
    },
}

PAYLOAD_COPYRIGHT_CREATE: BodySpec = {
    "required": ["copyright_holder_name", "copyright_contact_email", "license"],
    "example": {
        "copyright_holder_name": "Parsnip Maintainers",
        "copyright_contact_email": "maintainers@example.com",
        "license": "Apache-2.0",
        "configuration_id": 1,
    },
}

PAYLOAD_COPYRIGHT_UPDATE: BodySpec = {
    "required": [],
    "example": {
        "copyright_holder_name": "Parsnip Team",
        "copyright_contact_email": "team@example.com",
        "license": "Apache-2.0",
    },
}


POST_BODY_MAP: dict[str, BodySpec] = {
    "/parsers": PAYLOAD_PARSER_CREATE,
    "/parsers/{parser_name}": PAYLOAD_PARSER_CREATE_BY_PATH,
    "/parsers/{parser_name}/configuration": PAYLOAD_CONFIGURATION_CREATE,
    "/parsers/{parser_name}/bitfields": PAYLOAD_BITFIELD_CREATE,
    "/parsers/{parser_name}/enums": PAYLOAD_ENUM_CREATE,
    "/parsers/{parser_name}/objects": PAYLOAD_OBJECT_CREATE,
    "/parsers/{parser_name}/switches": PAYLOAD_SWITCH_CREATE,
    "/enums": PAYLOAD_ENUM_CREATE,
    "/enum_values": PAYLOAD_ENUM_VALUE_CREATE,
    "/enums/{enum_id}/enum_values": PAYLOAD_ENUM_VALUE_CREATE,
    "/bitfields": PAYLOAD_BITFIELD_CREATE,
    "/bitfield_fields": PAYLOAD_BITFIELD_FIELD_CREATE,
    "/bitfields/{bitfield_id}/bitfield_fields": PAYLOAD_BITFIELD_FIELD_CREATE,
    "/objects": PAYLOAD_OBJECT_CREATE,
    "/object_fields": PAYLOAD_OBJECT_FIELD_CREATE,
    "/objects/{object_id}/object_fields": PAYLOAD_OBJECT_FIELD_CREATE,
    "/inputs": PAYLOAD_INPUT_CREATE,
    "/object_fields/{field_id}/inputs": PAYLOAD_INPUT_CREATE,
    "/conditional_fields": PAYLOAD_CONDITIONAL_FIELD_CREATE,
    "/object_fields/{field_id}/conditional_fields": PAYLOAD_CONDITIONAL_FIELD_CREATE,
    "/conditional_tuples": PAYLOAD_CONDITIONAL_TUPLE_CREATE,
    "/conditional_fields/{conditional_id}/conditional_tuples": PAYLOAD_CONDITIONAL_TUPLE_CREATE,
    "/until_conditionals": PAYLOAD_UNTIL_CONDITIONAL_CREATE,
    "/object_fields/{field_id}/until_conditionals": PAYLOAD_UNTIL_CONDITIONAL_CREATE,
    "/switches": PAYLOAD_SWITCH_CREATE,
    "/switch_options": PAYLOAD_SWITCH_OPTION_CREATE,
    "/switches/{switch_id}/switch_options": PAYLOAD_SWITCH_OPTION_CREATE,
    "/switch_actions": PAYLOAD_SWITCH_ACTION_CREATE,
    "/dependencies": PAYLOAD_DEPENDENCY_CREATE,
    "/port_tuples": PAYLOAD_PORT_TUPLE_CREATE,
    "/configurations/{configuration_id}/port_tuples": PAYLOAD_PORT_TUPLE_CREATE,
    "/scopes": PAYLOAD_SCOPE_CREATE,
    "/configurations/{configuration_id}/scopes": PAYLOAD_SCOPE_CREATE,
    "/user_types": PAYLOAD_USER_TYPE_CREATE,
    "/configurations/{configuration_id}/user_types": PAYLOAD_USER_TYPE_CREATE,
    "/copyright_entries": PAYLOAD_COPYRIGHT_CREATE,
    "/configurations/{configuration_id}/copyright_entries": PAYLOAD_COPYRIGHT_CREATE,
}

PUT_BODY_MAP: dict[str, BodySpec] = {
    "/parsers/{parser_name}": PAYLOAD_PARSER_UPDATE,
    "/parsers/{parser_name}/configuration": PAYLOAD_CONFIGURATION_UPDATE,
    "/enums/{enum_id}": PAYLOAD_ENUM_UPDATE,
    "/enum_values/{value_id}": PAYLOAD_ENUM_VALUE_UPDATE,
    "/bitfields/{bitfield_id}": PAYLOAD_BITFIELD_UPDATE,
    "/bitfield_fields/{field_id}": PAYLOAD_BITFIELD_FIELD_UPDATE,
    "/objects/{object_id}": PAYLOAD_OBJECT_UPDATE,
    "/object_fields/{field_id}": PAYLOAD_OBJECT_FIELD_UPDATE,
    "/inputs/{input_id}": PAYLOAD_INPUT_UPDATE,
    "/conditional_fields/{conditional_id}": PAYLOAD_CONDITIONAL_FIELD_UPDATE,
    "/conditional_tuples/{tuple_id}": PAYLOAD_CONDITIONAL_TUPLE_UPDATE,
    "/until_conditionals/{until_id}": PAYLOAD_UNTIL_CONDITIONAL_UPDATE,
    "/switches/{switch_id}": PAYLOAD_SWITCH_UPDATE,
    "/switch_options/{option_id}": PAYLOAD_SWITCH_OPTION_UPDATE,
    "/switch_actions/{action_id}": PAYLOAD_SWITCH_ACTION_UPDATE,
    "/dependencies/{dependency_id}": PAYLOAD_DEPENDENCY_UPDATE,
    "/port_tuples/{id}": PAYLOAD_PORT_TUPLE_UPDATE,
    "/scopes/{id}": PAYLOAD_SCOPE_UPDATE,
    "/user_types/{id}": PAYLOAD_USER_TYPE_UPDATE,
    "/copyright_entries/{id}": PAYLOAD_COPYRIGHT_UPDATE,
}

ASSOCIATION_BODY_FIELD_MAP: dict[str, str] = {
    "/parsers/{parser_name}/bitfields": "bitfield_id",
    "/parsers/{parser_name}/enums": "enum_id",
    "/parsers/{parser_name}/objects": "object_id",
    "/parsers/{parser_name}/switches": "switch_id",
    "/bitfields/{bitfield_id}/bitfield_fields": "bitfield_field_id",
    "/enums/{enum_id}/enum_values": "enum_value_id",
    "/objects/{object_id}/object_fields": "object_field_id",
    "/objects/{object_id}/dependencies": "dependency_id",
    "/switches/{switch_id}/switch_options": "switch_option_id",
    "/switches/{switch_id}/dependencies": "dependency_id",
    "/switch_options/{option_id}/switch_action": "action_id",
    "/object_fields/{field_id}/inputs": "input_id",
    "/object_fields/{field_id}/conditional_fields": "conditional_field_id",
    "/object_fields/{field_id}/until_conditionals": "until_conditional_id",
    "/conditional_fields/{conditional_id}/conditional_tuples": "conditional_tuple_id",
    "/configurations/{configuration_id}/port_tuples": "port_tuple_id",
    "/configurations/{configuration_id}/scopes": "scope_id",
    "/configurations/{configuration_id}/user_types": "user_type_id",
    "/configurations/{configuration_id}/copyright_entries": "copyright_id",
}

DELETE_BODY_REQUIRED_PATHS = {
    "/parsers/{parser_name}/bitfields",
    "/parsers/{parser_name}/enums",
    "/parsers/{parser_name}/objects",
    "/parsers/{parser_name}/switches",
    "/bitfields/{bitfield_id}/bitfield_fields",
    "/enums/{enum_id}/enum_values",
    "/objects/{object_id}/object_fields",
    "/objects/{object_id}/dependencies",
    "/switches/{switch_id}/switch_options",
    "/switches/{switch_id}/dependencies",
    "/switch_options/{option_id}/switch_action",
    "/object_fields/{field_id}/inputs",
    "/object_fields/{field_id}/conditional_fields",
    "/object_fields/{field_id}/until_conditionals",
    "/conditional_fields/{conditional_id}/conditional_tuples",
    "/configurations/{configuration_id}/port_tuples",
    "/configurations/{configuration_id}/scopes",
    "/configurations/{configuration_id}/user_types",
    "/configurations/{configuration_id}/copyright_entries",
}

TAG_DESCRIPTIONS = {
    "root": "Root and health endpoints.",
    "parsers": "Parser lifecycle and parser-scoped associations.",
    "enums": "Enum definitions and parser-scoped enum management.",
    "enum_values": "Enum value resources.",
    "bitfields": "Bitfield definitions and parser-scoped bitfield associations.",
    "bitfield_fields": "Bitfield field resources and bitfield associations.",
    "objects": "Object resources and parser/object associations.",
    "object_fields": "Object field resources and field-level associations.",
    "inputs": "Input resources and object field input associations.",
    "conditional_fields": "Conditional field resources and associations.",
    "conditional_tuples": "Conditional tuple resources and associations.",
    "until_conditionals": "Until-conditional resources and associations.",
    "switches": "Switch resources and parser/switch associations.",
    "switch_options": "Switch option resources and switch/option/action associations.",
    "switch_actions": "Switch action resources.",
    "dependencies": "Dependency resources and switch/object dependency associations.",
    "configurations": "Configuration association collections.",
    "port_tuples": "Port tuple resources.",
    "scopes": "Scope resources.",
    "user_types": "User type resources.",
    "copyright_entries": "Copyright entry resources.",
}


def method_sort_key(method: str) -> int:
    lower = method.lower()
    if lower in HTTP_METHOD_ORDER:
        return HTTP_METHOD_ORDER.index(lower)
    return len(HTTP_METHOD_ORDER)


def normalize_path(flask_rule: str) -> tuple[str, list[dict[str, object]]]:
    params: list[dict[str, object]] = []

    def repl(match: re.Match[str]) -> str:
        converter = match.group(1)
        name = match.group(2)
        schema_type = "string"
        example: object = "example"
        if converter == "int":
            schema_type = "integer"
            example = 1
        elif converter == "float":
            schema_type = "number"
            example = 1.0
        elif name == "parser_name":
            example = "ExampleParser"
        elif name.endswith("_id") or name == "id":
            schema_type = "integer"
            example = 1

        params.append(
            {
                "name": name,
                "in": "path",
                "required": True,
                "schema": {"type": schema_type},
                "example": example,
            }
        )
        return "{" + name + "}"

    openapi_path = re.sub(r"<(?:(\w+):)?(\w+)>", repl, flask_rule)
    return openapi_path, params


def tag_for_path(path: str) -> str:
    stripped = path.strip("/")
    if not stripped:
        return "root"
    return stripped.split("/", 1)[0].replace("-", "_")


def summary_for_operation(method: str, path: str) -> str:
    cleaned = path.strip("/") or "root"
    cleaned = cleaned.replace("{", "").replace("}", "")
    cleaned = cleaned.replace("/", " ")
    return f"{method.upper()} {cleaned}"


def response_block(method: str) -> dict[str, dict[str, object]]:
    object_schema = {"type": "object", "additionalProperties": True}
    json_content = {"application/json": {"schema": object_schema}}

    base = {
        "400": {"description": "Invalid request", "content": json_content},
        "404": {"description": "Resource not found", "content": json_content},
        "500": {"description": "Server error", "content": json_content},
    }

    if method == "get":
        return {
            "200": {"description": "Success", "content": json_content},
            **base,
        }
    if method == "post":
        return {
            "201": {"description": "Created", "content": json_content},
            "200": {"description": "Success", "content": json_content},
            **base,
        }
    if method in {"put", "patch"}:
        return {
            "200": {"description": "Updated", "content": json_content},
            "204": {"description": "Updated (no content)"},
            **base,
        }
    if method == "delete":
        return {
            "204": {"description": "Deleted"},
            "200": {"description": "Deleted with JSON payload", "content": json_content},
            **base,
        }
    return {"200": {"description": "Success", "content": json_content}}


def infer_schema(value: Any) -> dict[str, Any]:
    if isinstance(value, bool):
        return {"type": "boolean"}
    if isinstance(value, int):
        return {"type": "integer"}
    if isinstance(value, float):
        return {"type": "number"}
    if isinstance(value, str):
        return {"type": "string"}
    if isinstance(value, list):
        if value:
            return {"type": "array", "items": infer_schema(value[0])}
        return {"type": "array", "items": {"type": "string"}}
    if isinstance(value, dict):
        properties = {k: infer_schema(v) for k, v in value.items()}
        return {
            "type": "object",
            "properties": properties,
            "additionalProperties": False,
        }
    return {"type": "string"}


def build_request_body(spec: BodySpec, required: bool) -> dict[str, Any]:
    example = spec["example"]
    schema = infer_schema(example)
    if isinstance(example, dict) and schema.get("type") == "object":
        required_fields = spec.get("required", [])
        schema["required"] = required_fields
    return {
        "required": required,
        "content": {
            "application/json": {
                "schema": schema,
                "example": example,
            }
        },
    }


def body_spec_for(method: str, path: str) -> tuple[BodySpec | None, bool]:
    if method == "post":
        spec = POST_BODY_MAP.get(path)
        if spec:
            return spec, True
        return None, False

    if method == "put":
        spec = PUT_BODY_MAP.get(path)
        if spec:
            return spec, True
        assoc_field = ASSOCIATION_BODY_FIELD_MAP.get(path)
        if assoc_field:
            return {"required": [assoc_field], "example": {assoc_field: 1}}, True
        return None, False

    if method == "patch":
        return None, False

    if method == "delete":
        if path in DELETE_BODY_REQUIRED_PATHS:
            assoc_field = ASSOCIATION_BODY_FIELD_MAP[path]
            return {"required": [assoc_field], "example": {assoc_field: 1}}, True
        return None, False

    return None, False


def operation_description(method: str, path: str) -> str:
    if method in {"post", "put", "delete"}:
        if path in POST_BODY_MAP or path in PUT_BODY_MAP or path in DELETE_BODY_REQUIRED_PATHS:
            return (
                "Prefilled request examples are included for fast Try-It validation in Scalar. "
                "Adjust IDs and names to match your local data state."
            )
    return "Route discovered from Flask blueprint registrations."


def build_spec(api_base_url: str) -> dict[str, object]:
    paths: dict[str, dict[str, object]] = {}
    tags_seen: dict[str, None] = {}

    rules = sorted(
        [rule for rule in app.url_map.iter_rules() if rule.endpoint != "static"],
        key=lambda r: (r.rule, r.endpoint),
    )

    for rule in rules:
        path, params = normalize_path(rule.rule)
        item = paths.setdefault(path, {})

        methods = sorted(
            [method.lower() for method in rule.methods if method in ROUTE_METHODS],
            key=method_sort_key,
        )
        for method in methods:
            tag = tag_for_path(path)
            tags_seen[tag] = None
            operation: dict[str, object] = {
                "summary": summary_for_operation(method, path),
                "description": operation_description(method, path),
                "operationId": f"{method}_{path.strip('/').replace('/', '_').replace('{', '').replace('}', '') or 'root'}",
                "tags": [tag],
                "responses": response_block(method),
            }
            if params:
                operation["parameters"] = params

            spec, required = body_spec_for(method, path)
            if spec:
                operation["requestBody"] = build_request_body(spec, required=required)

            item[method] = operation

    tags = []
    for tag_name in sorted(tags_seen.keys()):
        tags.append(
            {
                "name": tag_name,
                "description": TAG_DESCRIPTIONS.get(tag_name, f"{tag_name} endpoints."),
            }
        )

    return {
        "openapi": "3.1.0",
        "info": {
            "title": "Parsnip Backend API",
            "version": "2026.03",
            "description": (
                "Scalar API reference generated from Flask routes.\n\n"
                "This page is the full docs surface, including:\n"
                "- embedded test workbench\n"
                "- API contract notes\n"
                "- request/response forms\n"
                "- route, model, and validation references\n\n"
                "All write-capable endpoints include prefilled request examples for faster Try-It testing."
            ),
            "x-generated-on": str(date.today()),
        },
        "servers": [
            {"url": api_base_url, "description": "Configured API base URL"},
            {"url": "http://localhost:5000", "description": "Default local development API"},
        ],
        "tags": tags,
        "x-tagGroups": [
            {"name": "Core", "tags": ["root", "parsers", "configurations"]},
            {"name": "Enums & Bitfields", "tags": ["enums", "enum_values", "bitfields", "bitfield_fields"]},
            {
                "name": "Objects & Conditions",
                "tags": ["objects", "object_fields", "inputs", "conditional_fields", "conditional_tuples", "until_conditionals"],
            },
            {"name": "Switching & Dependencies", "tags": ["switches", "switch_options", "switch_actions", "dependencies"]},
            {"name": "Configuration Associations", "tags": ["port_tuples", "scopes", "user_types", "copyright_entries"]},
        ],
        "paths": paths,
    }


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Generate docs/openapi.json from Flask routes")
    parser.add_argument("--output", default=str(ROOT_DIR / "docs" / "openapi.json"))
    parser.add_argument("--api-base-url", default="http://localhost:5000")
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    output_path = Path(args.output)
    output_path.parent.mkdir(parents=True, exist_ok=True)

    spec = build_spec(api_base_url=args.api_base_url)
    output_path.write_text(json.dumps(spec, indent=2, sort_keys=False) + "\n", encoding="utf-8")
    print(f"Generated OpenAPI spec: {output_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

