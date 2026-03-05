#!/usr/bin/env python3
"""Generate an OpenAPI 3.1 spec from the Flask route map."""

from __future__ import annotations

import argparse
import importlib.util
import json
import re
import sys
import time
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
SampledResponse = dict[str, Any]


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


DELETE_BODY_REQUIRED_PATHS = set(ASSOCIATION_BODY_FIELD_MAP.keys())


def ts() -> int:
    return int(time.time())


def create_name(prefix: str, state: dict[str, Any]) -> str:
    return str(state.get(f"create_{prefix}", f"ScalarTry{prefix.capitalize()}_{ts()}"))


def default_state() -> dict[str, Any]:
    return {
        "seed_parser_name": "ScalarSeedParser",
        "create_parser_name": "ScalarCreateParser",
        "create_parser_name_by_path": "ScalarPathParser",
        "config_create_parser_name": "ScalarConfigCreateParser",
        "configuration_id": 1,
        "enum_id": 1,
        "enum_value_id": 1,
        "bitfield_id": 1,
        "bitfield_field_id": 1,
        "object_id": 1,
        "object_field_id": 1,
        "input_id": 1,
        "conditional_field_id": 1,
        "conditional_tuple_id": 1,
        "until_conditional_id": 1,
        "switch_action_id": 1,
        "switch_option_id": 1,
        "switch_id": 1,
        "dependency_id": 1,
        "port_tuple_id": 1,
        "scope_id": 1,
        "user_type_id": 1,
        "copyright_id": 1,
    }


def load_example_state(path: str | None) -> dict[str, Any]:
    state = default_state()
    if not path:
        return state
    file_path = Path(path)
    if not file_path.exists():
        return state
    try:
        loaded = json.loads(file_path.read_text(encoding="utf-8"))
    except json.JSONDecodeError:
        return state
    if isinstance(loaded, dict):
        state.update(loaded)
    return state


def load_scalar_intro_markdown() -> str:
    return "\n".join(
        [
            "Parsnip Backend API reference rendered directly in Scalar.",
            "",
            "- Use tag groups in the sidebar for all endpoints.",
            "- All write endpoints include prefilled request examples.",
            "- In docs mode, IDs and parser names are seeded automatically.",
            "",
            "<details><summary>Quick Start</summary>",
            "",
            "```bash",
            "./scripts/parsnip.sh docs",
            "```",
            "",
            "Opens Scalar docs at `http://127.0.0.1:8000/` with live API + seeded defaults.",
            "",
            "</details>",
            "",
            "<details><summary>Testing And Validation</summary>",
            "",
            "- Validate all prefilled Scalar operations:",
            "  - `./scripts/parsnip.sh docs-validate`",
            "- Audit OpenAPI route/schema completeness:",
            "  - `./scripts/parsnip.sh docs-audit`",
            "- Run full backend tests:",
            "  - `./scripts/parsnip.sh test`",
            "",
            "</details>",
            "",
            "<details><summary>Request And Response Conventions</summary>",
            "",
            "- Collection responses use `num_<resource_plural>` + `<resource_plural>`.",
            "- Singular responses include `<resource>_id`.",
            "- Association `PUT`/`DELETE` usually require an ID in body.",
            "- `204` responses return no content.",
            "",
            "</details>",
            "",
            "<details><summary>Reference Notes</summary>",
            "",
            "- Route and schema reference is generated from Flask blueprint registration.",
            "- Error responses follow `{ \"error\": \"...\" }`.",
            "- Endpoint-specific success response schemas/examples are included below each operation.",
            "",
            "</details>",
        ]
    ).strip()


def method_sort_key(method: str) -> int:
    lower = method.lower()
    if lower in HTTP_METHOD_ORDER:
        return HTTP_METHOD_ORDER.index(lower)
    return len(HTTP_METHOD_ORDER)


def normalize_path(flask_rule: str) -> tuple[str, list[dict[str, Any]]]:
    params: list[dict[str, Any]] = []

    def repl(match: re.Match[str]) -> str:
        converter = match.group(1)
        name = match.group(2)
        schema_type = "string"
        if converter == "int":
            schema_type = "integer"
        elif converter == "float":
            schema_type = "number"
        params.append(
            {
                "name": name,
                "in": "path",
                "required": True,
                "schema": {"type": schema_type},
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


ERROR_RESPONSE_SCHEMA = {
    "type": "object",
    "properties": {
        "error": {"type": "string"},
    },
    "required": ["error"],
    "additionalProperties": False,
}


def json_content(schema: dict[str, Any], example: Any | None = None) -> dict[str, Any]:
    content = {
        "application/json": {
            "schema": schema,
        }
    }
    if example is not None:
        content["application/json"]["example"] = example
    return content


def default_success_statuses(method: str) -> list[str]:
    if method == "get":
        return ["200"]
    if method == "post":
        return ["201", "200"]
    if method in {"put", "patch"}:
        return ["200", "204"]
    if method == "delete":
        return ["204", "200"]
    return ["200"]


def success_description(method: str, status: str) -> str:
    if method == "post" and status == "201":
        return "Created"
    if method in {"put", "patch"} and status == "204":
        return "Updated (no content)"
    if method == "delete" and status == "204":
        return "Deleted"
    if method == "delete" and status == "200":
        return "Deleted with JSON payload"
    if status == "200":
        return "Success"
    return "Success"


def default_success_schema(method: str, status: str) -> dict[str, Any] | None:
    if status == "204":
        return None
    if method == "post" and status == "201":
        return {
            "type": "object",
            "additionalProperties": True,
        }
    return {
        "type": "object",
        "additionalProperties": True,
    }


def response_block(method: str, sampled: SampledResponse | None = None) -> dict[str, dict[str, Any]]:
    sampled = sampled or {}
    responses: dict[str, dict[str, Any]] = {}
    success_statuses = default_success_statuses(method)
    if sampled:
        success_statuses = sorted(sampled.keys(), key=lambda value: int(value))

    for status in success_statuses:
        entry: dict[str, Any] = {"description": success_description(method, status)}
        sample_for_status = sampled.get(status)
        if sample_for_status is not None:
            if sample_for_status.get("body") is not None:
                sample_body = sample_for_status["body"]
                entry["content"] = json_content(infer_schema(sample_body), sample_body)
        else:
            schema = default_success_schema(method, status)
            if schema is not None:
                entry["content"] = json_content(schema)
        responses[status] = entry

    error_content = json_content(ERROR_RESPONSE_SCHEMA, {"error": "Human-readable message"})
    responses["400"] = {"description": "Invalid request", "content": error_content}
    responses["404"] = {"description": "Resource not found", "content": error_content}
    responses["500"] = {"description": "Server error", "content": error_content}
    return responses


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
        return {
            "type": "object",
            "properties": {k: infer_schema(v) for k, v in value.items()},
            "additionalProperties": False,
        }
    return {"type": "string"}


def state_value_for_id_field(field: str, state: dict[str, Any]) -> int:
    mapping = {
        "configuration_id": "configuration_id",
        "enum_id": "enum_id",
        "enum_value_id": "enum_value_id",
        "bitfield_id": "bitfield_id",
        "bitfield_field_id": "bitfield_field_id",
        "object_id": "object_id",
        "object_field_id": "object_field_id",
        "input_id": "input_id",
        "conditional_field_id": "conditional_field_id",
        "conditional_tuple_id": "conditional_tuple_id",
        "until_conditional_id": "until_conditional_id",
        "switch_action_id": "switch_action_id",
        "switch_option_id": "switch_option_id",
        "switch_id": "switch_id",
        "dependency_id": "dependency_id",
        "port_tuple_id": "port_tuple_id",
        "scope_id": "scope_id",
        "user_type_id": "user_type_id",
        "copyright_id": "copyright_id",
        "action_id": "switch_action_id",
        "option_id": "switch_option_id",
        "switch_id": "switch_id",
        "value_id": "enum_value_id",
        "field_id": "object_field_id",
        "tuple_id": "conditional_tuple_id",
        "until_id": "until_conditional_id",
        "conditional_id": "conditional_field_id",
        "dependency_id": "dependency_id",
        "id": "port_tuple_id",
    }
    key = mapping.get(field, "")
    return int(state.get(key, 1))


def build_body_specs(state: dict[str, Any]) -> dict[tuple[str, str], BodySpec]:
    seeded_parser = str(state.get("seed_parser_name"))
    return {
        ("post", "/parsers"): {
            "required": ["parser_name"],
            "example": {"parser_name": str(state.get("create_parser_name"))},
        },
        ("post", "/parsers/{parser_name}"): {
            "required": [],
            "example": {},
        },
        ("put", "/parsers/{parser_name}"): {
            "required": [],
            "example": {},
        },
        ("post", "/parsers/{parser_name}/configuration"): {
            "required": ["entry_point", "uses_tcp", "uses_layer_2", "uses_udp"],
            "example": {
                "entry_point": "parse",
                "uses_tcp": True,
                "uses_layer_2": False,
                "uses_udp": False,
            },
        },
        ("put", "/parsers/{parser_name}/configuration"): {
            "required": [],
            "example": {
                "entry_point": "parse_updated",
                "uses_tcp": True,
                "uses_layer_2": False,
                "uses_udp": False,
            },
        },
        ("post", "/enums"): {
            "required": ["enum_name", "enum_size"],
            "example": {"enum_name": create_name("enum", state), "enum_size": 8},
        },
        ("put", "/enums/{enum_id}"): {
            "required": ["enum_name", "enum_size"],
            "example": {"enum_name": "ScalarEnumUpdated", "enum_size": 8},
        },
        ("post", "/parsers/{parser_name}/enums"): {
            "required": ["enum_name", "enum_size"],
            "example": {"enum_name": f"{seeded_parser}_ScopedEnum", "enum_size": 8},
        },
        ("post", "/enum_values"): {
            "required": ["enum_value_name", "enum_value", "enum_log_value"],
            "example": {
                "enum_value_name": "OK",
                "enum_value": "1",
                "enum_log_value": "OK",
                "enum_id": int(state.get("enum_id", 1)),
            },
        },
        ("put", "/enum_values/{value_id}"): {
            "required": ["enum_value_name", "enum_value", "enum_log_value"],
            "example": {
                "enum_value_name": "OK_UPDATED",
                "enum_value": "2",
                "enum_log_value": "OK_UPDATED",
            },
        },
        ("post", "/enums/{enum_id}/enum_values"): {
            "required": ["enum_value_name", "enum_value", "enum_log_value"],
            "example": {
                "enum_value_name": "E_SCOPED",
                "enum_value": "3",
                "enum_log_value": "Scoped value",
            },
        },
        ("post", "/bitfields"): {
            "required": ["bitfield_name", "bitfield_size"],
            "example": {"bitfield_name": create_name("bitfield", state), "bitfield_size": 32},
        },
        ("put", "/bitfields/{bitfield_id}"): {
            "required": ["bitfield_name", "bitfield_size"],
            "example": {"bitfield_name": "ScalarBitfieldUpdated", "bitfield_size": 32},
        },
        ("post", "/parsers/{parser_name}/bitfields"): {
            "required": ["bitfield_name", "bitfield_size"],
            "example": {"bitfield_name": f"{seeded_parser}_ScopedBitfield", "bitfield_size": 32},
        },
        ("post", "/bitfield_fields"): {
            "required": ["bitfield_field_name", "bitfield_field_type", "bitfield_field_starting_bit"],
            "example": {
                "bitfield_field_name": "ACK",
                "bitfield_field_type": "uint",
                "bitfield_field_starting_bit": 0,
                "bitfield_field_ending_bit": 0,
            },
        },
        ("put", "/bitfield_fields/{field_id}"): {
            "required": ["bitfield_field_name", "bitfield_field_type", "bitfield_field_starting_bit"],
            "example": {
                "bitfield_field_name": "ACK_UPDATED",
                "bitfield_field_type": "uint",
                "bitfield_field_starting_bit": 0,
                "bitfield_field_ending_bit": 1,
            },
        },
        ("post", "/bitfields/{bitfield_id}/bitfield_fields"): {
            "required": ["bitfield_field_name", "bitfield_field_type", "bitfield_field_starting_bit"],
            "example": {
                "bitfield_field_name": "SCOPED_FLAG",
                "bitfield_field_type": "uint",
                "bitfield_field_starting_bit": 0,
                "bitfield_field_ending_bit": 0,
            },
        },
        ("post", "/objects"): {
            "required": ["object_name"],
            "example": {"object_name": create_name("object", state)},
        },
        ("put", "/objects/{object_id}"): {
            "required": [],
            "example": {"object_name": "ScalarObjectUpdated"},
        },
        ("post", "/parsers/{parser_name}/objects"): {
            "required": ["object_name"],
            "example": {"object_name": f"{seeded_parser}_ScopedObject"},
        },
        ("post", "/object_fields"): {
            "required": ["object_field_offset", "object_field_name", "object_field_type"],
            "example": {
                "object_field_offset": 0,
                "object_field_name": "field_a",
                "object_field_type": "uint",
                "object_field_size": 8,
            },
        },
        ("put", "/object_fields/{field_id}"): {
            "required": [],
            "example": {"object_field_name": "field_a_updated"},
        },
        ("post", "/objects/{object_id}/object_fields"): {
            "required": ["object_field_offset", "object_field_name", "object_field_type"],
            "example": {
                "object_field_offset": 0,
                "object_field_name": "obj_field",
                "object_field_type": "uint",
                "object_field_size": 8,
            },
        },
        ("post", "/inputs"): {
            "required": ["source", "is_additional"],
            "example": {"source": "packet.length", "is_additional": False},
        },
        ("put", "/inputs/{input_id}"): {
            "required": ["source", "is_additional"],
            "example": {"source": "packet.length_updated", "is_additional": True},
        },
        ("post", "/object_fields/{field_id}/inputs"): {
            "required": ["source", "is_additional"],
            "example": {"source": "field.length", "is_additional": False},
        },
        ("post", "/conditional_fields"): {
            "required": ["conditional_and", "conditional_or"],
            "example": {"conditional_and": True, "conditional_or": False},
        },
        ("put", "/conditional_fields/{conditional_id}"): {
            "required": [],
            "example": {"conditional_and": False},
        },
        ("post", "/object_fields/{field_id}/conditional_fields"): {
            "required": ["conditional_and", "conditional_or"],
            "example": {"conditional_and": True, "conditional_or": False},
        },
        ("post", "/conditional_tuples"): {
            "required": ["indicator", "operator", "value"],
            "example": {"indicator": "flag", "operator": "==", "value": 1},
        },
        ("put", "/conditional_tuples/{tuple_id}"): {
            "required": [],
            "example": {"value": 2},
        },
        ("post", "/conditional_fields/{conditional_id}/conditional_tuples"): {
            "required": ["indicator", "operator", "value"],
            "example": {"indicator": "flag", "operator": "==", "value": 1},
        },
        ("post", "/until_conditionals"): {
            "required": ["condition_type", "indicator", "minus"],
            "example": {"condition_type": "size", "indicator": "length", "minus": 1},
        },
        ("put", "/until_conditionals/{until_id}"): {
            "required": [],
            "example": {"minus": 0},
        },
        ("post", "/object_fields/{field_id}/until_conditionals"): {
            "required": ["condition_type", "indicator", "minus"],
            "example": {"condition_type": "size", "indicator": "length", "minus": 1},
        },
        ("post", "/switch_actions"): {
            "required": [
                "switch_action_name",
                "switch_action_type",
                "switch_action_reference_type",
                "switch_action_scope",
            ],
            "example": {
                "switch_action_name": create_name("switch_action", state),
                "switch_action_type": "uint",
                "switch_action_reference_type": "uint",
                "switch_action_scope": "global",
            },
        },
        ("put", "/switch_actions/{action_id}"): {
            "required": [],
            "example": {"switch_action_name": "ScalarActionUpdated"},
        },
        ("post", "/switch_options"): {
            "required": ["switch_option_value", "action_id"],
            "example": {
                "switch_option_value": "1",
                "action_id": int(state.get("switch_action_id", 1)),
            },
        },
        ("put", "/switch_options/{option_id}"): {
            "required": [],
            "example": {"switch_option_value": "2"},
        },
        ("post", "/switches"): {
            "required": ["switch_name", "switch_option_ids"],
            "example": {
                "switch_name": create_name("switch", state),
                "switch_option_ids": [int(state.get("switch_option_id", 1))],
            },
        },
        ("put", "/switches/{switch_id}"): {
            "required": [],
            "example": {"switch_name": "ScalarSwitchUpdated"},
        },
        ("post", "/parsers/{parser_name}/switches"): {
            "required": ["switch_name", "switch_option_ids"],
            "example": {
                "switch_name": f"{seeded_parser}_ScopedSwitch",
                "switch_option_ids": [int(state.get("switch_option_id", 1))],
            },
        },
        ("post", "/switches/{switch_id}/switch_options"): {
            "required": ["switch_option_value", "action_id"],
            "example": {
                "switch_option_value": "7",
                "action_id": int(state.get("switch_action_id", 1)),
            },
        },
        ("post", "/dependencies"): {
            "required": ["name", "type"],
            "example": {"name": create_name("dependency", state), "type": "uint", "size": 8},
        },
        ("put", "/dependencies/{dependency_id}"): {
            "required": [],
            "example": {"name": "scalar_dependency_updated"},
        },
        ("post", "/port_tuples"): {
            "required": ["tcp_or_udp", "number"],
            "example": {"tcp_or_udp": "tcp", "number": 443},
        },
        ("put", "/port_tuples/{id}"): {
            "required": ["tcp_or_udp", "number"],
            "example": {"tcp_or_udp": "udp", "number": 53},
        },
        ("post", "/configurations/{configuration_id}/port_tuples"): {
            "required": ["tcp_or_udp", "number"],
            "example": {"tcp_or_udp": "tcp", "number": 8443},
        },
        ("post", "/scopes"): {
            "required": ["name"],
            "example": {"name": create_name("scope", state)},
        },
        ("put", "/scopes/{id}"): {
            "required": ["name"],
            "example": {"name": "scalar_scope_updated"},
        },
        ("post", "/configurations/{configuration_id}/scopes"): {
            "required": ["name"],
            "example": {"name": "configuration_scope"},
        },
        ("post", "/user_types"): {
            "required": ["type_name"],
            "example": {"type_name": create_name("user_type", state), "function_name": "to_uint", "return_type": "uint"},
        },
        ("put", "/user_types/{id}"): {
            "required": ["type_name"],
            "example": {"type_name": "scalar_user_type_updated", "function_name": "to_uint", "return_type": "uint"},
        },
        ("post", "/configurations/{configuration_id}/user_types"): {
            "required": ["type_name"],
            "example": {"type_name": "configuration_user_type", "function_name": "to_uint", "return_type": "uint"},
        },
        ("post", "/copyright_entries"): {
            "required": ["copyright_holder_name", "copyright_contact_email", "license"],
            "example": {
                "copyright_holder_name": "Parsnip",
                "copyright_contact_email": "parsnip@example.com",
                "license": "Apache-2.0",
            },
        },
        ("put", "/copyright_entries/{id}"): {
            "required": ["copyright_holder_name", "copyright_contact_email", "license"],
            "example": {
                "copyright_holder_name": "Parsnip Updated",
                "copyright_contact_email": "parsnip@example.com",
                "license": "Apache-2.0",
            },
        },
        ("post", "/configurations/{configuration_id}/copyright_entries"): {
            "required": ["copyright_holder_name", "copyright_contact_email", "license"],
            "example": {
                "copyright_holder_name": "Parsnip Config",
                "copyright_contact_email": "parsnip@example.com",
                "license": "Apache-2.0",
            },
        },
    }


def path_param_example(name: str, path: str, method: str, state: dict[str, Any]) -> Any:
    if name == "parser_name":
        if method == "post" and path == "/parsers/{parser_name}":
            return state.get("create_parser_name_by_path")
        if method == "post" and path == "/parsers/{parser_name}/configuration":
            return state.get("config_create_parser_name", state.get("seed_parser_name"))
        return state.get("seed_parser_name")

    if name in {
        "enum_id",
        "value_id",
        "bitfield_id",
        "object_id",
        "input_id",
        "conditional_id",
        "tuple_id",
        "until_id",
        "switch_id",
        "option_id",
        "action_id",
        "dependency_id",
        "configuration_id",
    }:
        return state_value_for_id_field(name, state)

    if name == "field_id":
        if path.startswith("/bitfield_fields/"):
            return int(state.get("bitfield_field_id", 1))
        return int(state.get("object_field_id", 1))

    if name == "id":
        if path.startswith("/port_tuples/"):
            return int(state.get("port_tuple_id", 1))
        if path.startswith("/scopes/"):
            return int(state.get("scope_id", 1))
        if path.startswith("/user_types/"):
            return int(state.get("user_type_id", 1))
        if path.startswith("/copyright_entries/"):
            return int(state.get("copyright_id", 1))
        return 1

    return "example"


def build_request_body(spec: BodySpec) -> dict[str, Any]:
    example = spec["example"]
    schema = infer_schema(example)
    required_fields = spec.get("required", [])
    if isinstance(example, dict) and schema.get("type") == "object":
        schema["required"] = required_fields

    body_required = spec.get("body_required")
    if body_required is None:
        body_required = bool(required_fields)

    return {
        "required": bool(body_required),
        "content": {
            "application/json": {
                "schema": schema,
                "example": example,
            }
        },
    }


def body_spec_for(method: str, path: str, body_specs: dict[tuple[str, str], BodySpec], state: dict[str, Any]) -> BodySpec | None:
    spec = body_specs.get((method, path))
    if spec is not None:
        return spec

    if method in {"put", "delete"} and path in ASSOCIATION_BODY_FIELD_MAP:
        field = ASSOCIATION_BODY_FIELD_MAP[path]
        return {
            "required": [field],
            "example": {field: state_value_for_id_field(field, state)},
        }
    return None


def path_with_examples(path: str, method: str, state: dict[str, Any]) -> str:
    rendered = path
    for match in re.finditer(r"\{([^}]+)\}", path):
        name = match.group(1)
        rendered = rendered.replace("{" + name + "}", str(path_param_example(name, path, method, state)))
    return rendered


def _load_seed_module():
    seed_script = ROOT_DIR / "scripts" / "seed_scalar_examples.py"
    spec = importlib.util.spec_from_file_location("seed_scalar_examples", seed_script)
    if spec is None or spec.loader is None:
        raise RuntimeError(f"Unable to load seed script: {seed_script}")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def maybe_json_body(response) -> Any | None:
    if response.status_code == 204:
        return None
    content_type = response.headers.get("Content-Type", "")
    if "application/json" not in content_type.lower():
        return None
    try:
        return response.json()
    except ValueError:
        return None


def normalize_sample_value(value: Any) -> Any:
    if isinstance(value, dict):
        normalized: dict[str, Any] = {}
        for key, raw in value.items():
            if key.endswith("_id") and isinstance(raw, int):
                normalized[key] = 1
                continue
            if key.endswith("_ids") and isinstance(raw, list):
                if not raw:
                    normalized[key] = []
                else:
                    normalized[key] = [1]
                continue
            normalized[key] = normalize_sample_value(raw)
        return normalized
    if isinstance(value, list):
        if not value:
            return []
        # Keep examples compact and readable in Scalar. Large arrays slow down
        # rendering and overwhelm users when a single representative item is enough.
        return [normalize_sample_value(value[0])]
    if isinstance(value, str):
        match = re.match(r"^(Scalar[A-Za-z0-9_]+?)_\d+$", value)
        if match:
            return match.group(1)
    return value


def sample_operation_responses(
    *,
    api_base_url: str,
    operations: list[tuple[str, str]],
) -> dict[tuple[str, str], SampledResponse]:
    try:
        import requests
    except Exception as exc:  # pragma: no cover - dependency import guard
        raise RuntimeError("Sampling responses requires `requests` to be installed.") from exc

    seed_module = _load_seed_module()
    sampled: dict[tuple[str, str], SampledResponse] = {}

    for index, (method, path) in enumerate(operations, start=1):
        try:
            state = seed_module.create_seed_state(api_base_url)
        except Exception as exc:
            print(
                f"[openapi-sample] WARN seed failed for {method.upper()} {path}: {exc}",
                file=sys.stderr,
            )
            continue
        body_specs = build_body_specs(state)

        request_path = path_with_examples(path, method, state)
        body = None
        if method in {"post", "put", "patch", "delete"}:
            spec = body_spec_for(method, path, body_specs, state)
            if spec is not None:
                body = spec.get("example")

        try:
            response = requests.request(
                method.upper(),
                api_base_url.rstrip("/") + request_path,
                json=body,
                timeout=25,
            )
        except Exception as exc:
            print(
                f"[openapi-sample] WARN request failed for {method.upper()} {path}: {exc}",
                file=sys.stderr,
            )
            continue

        status = str(response.status_code)
        if response.status_code < 200 or response.status_code >= 300:
            print(
                f"[openapi-sample] WARN {method.upper()} {path} -> {response.status_code}",
                file=sys.stderr,
            )
            continue

        sampled[(method, path)] = {
            status: {
                "body": normalize_sample_value(maybe_json_body(response)),
            }
        }
        if index % 20 == 0:
            print(f"[openapi-sample] sampled {index}/{len(operations)} operations", file=sys.stderr)

    return sampled


def operation_description(method: str, path: str) -> str:
    if method in {"post", "put", "delete"}:
        return (
            "Prefilled request examples are validated against current API-required fields. "
            "IDs and parser names are seeded during docs startup."
        )
    return "Route discovered from Flask blueprint registration."


def build_spec(api_base_url: str, example_state: dict[str, Any], *, sample_responses: bool = False) -> dict[str, Any]:
    body_specs = build_body_specs(example_state)

    paths: dict[str, dict[str, Any]] = {}
    tags_seen: dict[str, None] = {}

    rules = sorted(
        [rule for rule in app.url_map.iter_rules() if rule.endpoint != "static"],
        key=lambda r: (r.rule, r.endpoint),
    )
    operations: list[tuple[str, str]] = []
    for rule in rules:
        path, _ = normalize_path(rule.rule)
        methods = sorted(
            [method.lower() for method in rule.methods if method in ROUTE_METHODS],
            key=method_sort_key,
        )
        for method in methods:
            operations.append((method, path))

    sampled_success: dict[tuple[str, str], SampledResponse] = {}
    if sample_responses:
        sampled_success = sample_operation_responses(
            api_base_url=api_base_url,
            operations=operations,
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

            op_params = []
            for param in params:
                op_param = dict(param)
                op_param["example"] = path_param_example(
                    op_param["name"],
                    path,
                    method,
                    example_state,
                )
                op_params.append(op_param)

            operation: dict[str, Any] = {
                "summary": summary_for_operation(method, path),
                "description": operation_description(method, path),
                "operationId": f"{method}_{path.strip('/').replace('/', '_').replace('{', '').replace('}', '') or 'root'}",
                "tags": [tag],
                "responses": response_block(method, sampled_success.get((method, path))),
            }
            if op_params:
                operation["parameters"] = op_params

            spec = body_spec_for(method, path, body_specs, example_state)
            if spec is not None:
                operation["requestBody"] = build_request_body(spec)

            item[method] = operation

    tags = [
        {"name": name, "description": TAG_DESCRIPTIONS.get(name, f"{name} endpoints.")}
        for name in sorted(tags_seen.keys())
    ]

    configured_server = {"url": api_base_url, "description": "Configured API base URL"}
    default_server = {"url": "http://localhost:5000", "description": "Default local development API"}
    servers = [configured_server]
    if configured_server["url"].rstrip("/") != default_server["url"].rstrip("/"):
        servers.append(default_server)

    return {
        "openapi": "3.1.0",
        "info": {
            "title": "Parsnip Backend API",
            "version": "2026.03",
            "description": load_scalar_intro_markdown(),
            "contact": {"name": "Parsnip Backend"},
            "license": {"name": "Apache-2.0"},
            "x-generated-on": str(date.today()),
        },
        "servers": servers,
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
    parser.add_argument("--examples-state", default=None)
    parser.add_argument(
        "--sample-responses",
        action="store_true",
        help="Call each endpoint with prefilled examples to infer success response schemas/examples.",
    )
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    output_path = Path(args.output)
    output_path.parent.mkdir(parents=True, exist_ok=True)

    state = load_example_state(args.examples_state)
    spec = build_spec(
        api_base_url=args.api_base_url,
        example_state=state,
        sample_responses=args.sample_responses,
    )
    output_path.write_text(json.dumps(spec, indent=2, sort_keys=False) + "\n", encoding="utf-8")
    print(f"Generated OpenAPI spec: {output_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
