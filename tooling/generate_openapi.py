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

EXTERNAL_SAMPLE_OPERATIONS = {
    ("post", "/parsers/compile"),
    ("post", "/parsers/{parser_id}/compile"),
}

BodySpec = dict[str, Any]
SampledResponse = dict[str, Any]
MAX_ENUM_VALUE = 18446744073709551615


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
    "/parsers/{parser_id}/bitfields": "bitfield_id",
    "/parsers/{parser_id}/enums": "enum_id",
    "/parsers/{parser_id}/objects": "object_id",
    "/parsers/{parser_id}/switches": "switch_id",
    "/bitfields/{bitfield_id}/bitfield_fields": "bitfield_field_id",
    "/enums/{enum_id}/enum_values": "enum_value_id",
    "/objects/{object_id}/object_fields": "object_field_id",
    "/objects/{object_id}/dependencies": "dependency_id",
    "/switches/{switch_id}/switch_options": "switch_option_id",
    "/switches/{switch_id}/dependencies": "dependency_id",
    "/switch_options/{option_id}/switch_action": "action_id",
    "/switch_actions/{action_id}/inputs": "input_id",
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
        "parser_id": 1,
        "configless_parser_id": 2,
        "seed_parser_name": "ScalarSeedParser",
        "create_parser_name": "ScalarCreateParser",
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
            "- In docs mode, parser and resource IDs are seeded automatically.",
            "",
            "<details><summary>Quick Start</summary>",
            "",
            "```bash",
            "./tooling/parsnip.sh backend-dev",
            "```",
            "",
            "Opens Scalar docs at `http://127.0.0.1:8000/` with live API + seeded defaults.",
            "",
            "</details>",
            "",
            "<details><summary>API Structure At A Glance</summary>",
            "",
            "- **Parser** is the top-level aggregate addressed by `parser_id` after creation.",
            "- Create and update parser records from `/parsers`; parser-scoped routes use `/parsers/{parser_id}/...`.",
            "- A parser can reference one **Configuration** via `/parsers/{parser_id}/configuration`.",
            "- **Configurations** also have top-level CRUD at `/configurations` and `/configurations/{configuration_id}`.",
            "- Parser-scoped core resources:",
            "  - **Enums** (and nested **Enum Values**)",
            "  - **Bitfields** (and nested **Bitfield Fields**)",
            "  - **Objects** (and nested **Object Fields**)",
            "  - **Switches** (and nested **Switch Options** / **Switch Actions**)",
            "- **Object Fields** can own:",
            "  - **Inputs**",
            "  - **Conditional Fields** (and nested **Conditional Tuples**)",
            "  - **Until Conditionals**",
            "- **Dependencies** attach to **Objects** or **Switches** only through their dedicated association routes.",
            "- Configuration-scoped resources:",
            "  - **Port Tuples**, **Scopes**, **User Types**, **Copyright Entries**",
            "",
            "</details>",
            "",
            "<details><summary>Testing And Validation</summary>",
            "",
            "- Validate all prefilled Scalar operations:",
            "  - `./tooling/run-scalar-prefill-validation.sh`",
            "- Audit OpenAPI route/schema completeness:",
            "  - `source .venv/bin/activate && PYTHONPATH=api .venv/bin/python tooling/audit_openapi_consistency.py`",
            "- Run full backend tests:",
            "  - `./tooling/run-tests.sh`",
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
        "error": {
            "type": "string",
            "description": "Human-readable reason why the request could not be completed.",
        },
    },
    "required": ["error"],
    "additionalProperties": False,
}


RESOURCE_ARRAY_FIELD_DESCRIPTIONS = {
    "parsers": "Array of parser records.",
    "enums": "Array of enum records.",
    "enum_values": "Array of enum value records.",
    "bitfields": "Array of bitfield records.",
    "bitfield_fields": "Array of bitfield field records.",
    "objects": "Array of object records.",
    "object_fields": "Array of object field records.",
    "inputs": "Array of input records.",
    "conditional_fields": "Array of conditional field records.",
    "conditional_tuples": "Array of conditional tuple records.",
    "until_conditionals": "Array of until-conditional records.",
    "switches": "Array of switch records.",
    "switch_options": "Array of switch option records.",
    "switch_actions": "Array of switch action records.",
    "dependencies": "Array of dependency records.",
    "port_tuples": "Array of port tuple records.",
    "scopes": "Array of scope records.",
    "user_types": "Array of user type records.",
    "copyright_entries": "Array of copyright entry records.",
    "try": "Suggested endpoint paths to try from the API root.",
}


EXPLICIT_FIELD_DESCRIPTIONS = {
    "message": "Human-readable API banner message returned by the root endpoint.",
    "status": "Service health status. Expected value is `ok` when healthy.",
    "error": "Human-readable reason why the request could not be completed.",
    "parser_id": "Unique identifier of the parser record.",
    "parser_name": "Human-readable parser name used when creating or renaming a parser.",
    "configuration_id": "Unique identifier of the configuration record.",
    "entry_point": "Name of the top-level parser function entry point.",
    "uses_tcp": "Set to `true` when the parser processes TCP/IP payloads.",
    "uses_udp": "Set to `true` when the parser processes UDP payloads.",
    "uses_layer_2": "Set to `true` when parsing starts at a Layer-2 frame boundary.",
    "ethernet_protocol_number": "EtherType/protocol number used for Layer-2 parsing (for example `2048`).",
    "version": "Parser/configuration version string (for example `1.0.0`).",
    "short_description": "Short human-readable summary of the parser/configuration.",
    "long_description": "Detailed human-readable description of parser behavior and intent.",
    "conversion_file": "Filename or path to the conversion helper script.",
    "signature_file": "Filename or path to the signature definition file.",
    "gitignore": "Gitignore pattern text associated with generated parser artifacts.",
    "port_tuple_id": "Unique identifier of the port tuple record.",
    "number": "Network port number as an integer (for example `53` or `443`).",
    "tcp_or_udp": "Transport protocol label for the port tuple. Expected values: `tcp` or `udp`.",
    "scope_id": "Unique identifier of the scope record.",
    "name": "Dependency name used in parser logic and references.",
    "user_type_id": "Unique identifier of the user-defined type record.",
    "type_name": "User-defined type name used in parser field declarations.",
    "function_name": "Function name used to convert or interpret the user-defined type.",
    "return_type": "Declared return type for the user-defined type conversion function.",
    "copyright_id": "Unique identifier of the copyright entry record.",
    "copyright_holder_name": "Legal copyright holder name.",
    "copyright_contact_email": "Contact email for copyright or licensing inquiries.",
    "license": "License identifier text (for example `Apache-2.0`).",
    "enum_id": "Unique identifier of the enum record.",
    "enum_name": "Enum type name.",
    "enum_reference": "Reference source for the enum definition (for example RFC section or spec ID).",
    "enum_notes": "Additional notes explaining enum purpose or semantics.",
    "enum_size": "Bit width of the enum storage type. Expected values: `8`, `16`, `32`, or `64`.",
    "enum_endianness": "Byte order for the enum value representation (`big` or `little`).",
    "enum_value_id": "Unique identifier of the enum value record.",
    "enum_value_name": "Enum label/key name.",
    "enum_value": "Raw enum value as an unsigned integer. It must fit within the parent enum's bit width and within the backend's unsigned 64-bit maximum.",
    "enum_log_value": "Display/log-friendly value for the enum entry.",
    "enum_value_note": "Additional notes about the enum value.",
    "bitfield_id": "Unique identifier of the bitfield record.",
    "bitfield_name": "Bitfield type name.",
    "bitfield_reference": "Reference source for the bitfield definition.",
    "bitfield_note": "Additional notes describing the bitfield.",
    "bitfield_size": "Total bit width of the bitfield.",
    "bitfield_endianness": "Byte order used by the bitfield (`big` or `little`).",
    "bitfield_field_id": "Unique identifier of the bitfield field record.",
    "bitfield_field_name": "Bitfield member name.",
    "bitfield_field_description": "Human-readable explanation of what this bitfield member represents.",
    "bitfield_field_note": "Additional implementation notes for this bitfield member.",
    "bitfield_field_type": "Declared data type of the bitfield member (for example `uint` or `enum`).",
    "bitfield_field_reference_type": "Referenced type name when the bitfield member points to another type.",
    "bitfield_field_starting_bit": "Zero-based inclusive starting bit position in the parent bitfield.",
    "bitfield_field_ending_bit": "Zero-based inclusive ending bit position in the parent bitfield.",
    "object_id": "Unique identifier of the object record.",
    "object_name": "Object type name.",
    "object_reference": "Reference source for the object definition.",
    "object_note": "Additional notes about the object.",
    "log_independently": "If `true`, object values are logged independently.",
    "log_with_parent": "If `true`, object values are logged alongside the parent context.",
    "object_field_id": "Unique identifier of the object field record.",
    "object_field_offset": "Zero-based field offset within the object structure.",
    "object_field_name": "Object field name.",
    "object_field_description": "Human-readable description of the object field meaning.",
    "object_field_type": "Declared data type of the object field.",
    "object_field_size": "Bit width for fixed-width object field types.",
    "object_field_notes": "Additional notes for implementers about this object field.",
    "object_field_reference_type": "Referenced enum/object/bitfield/switch name for indirect field types.",
    "object_field_element_type": "Element type for array/list style object fields.",
    "object_field_reference_scope": "Scope where `object_field_reference_type` should be resolved.",
    "object_field_endianness": "Byte order for this object field (`big` or `little`).",
    "input_id": "Unique identifier of the input record.",
    "source": "Expression or path used as the input source (for example `packet.length`).",
    "is_additional": "If `true`, this input is supplemental rather than primary.",
    "conditional_field_id": "Unique identifier of the conditional field record.",
    "conditional_and": "Set to `true` to combine conditional tuples with logical AND.",
    "conditional_or": "Set to `true` to combine conditional tuples with logical OR.",
    "conditional_tuple_id": "Unique identifier of the conditional tuple record.",
    "indicator": "Field or signal name referenced by the condition.",
    "operator": "Comparison operator used by the condition (for example `==`, `!=`, `>`, `<`).",
    "value": "Comparison value used by the condition.",
    "until_conditional_id": "Unique identifier of the until-conditional record.",
    "condition_type": "Until-condition mode (for example `size`).",
    "minus": "Integer decrement applied when evaluating the until-condition.",
    "switch_id": "Unique identifier of the switch record.",
    "switch_name": "Switch structure name.",
    "switch_option_id": "Unique identifier of the switch option record.",
    "switch_option_value": "Match/discriminant value for this switch option.",
    "switch_action_id": "Unique identifier of the switch action record.",
    "switch_action_name": "Switch action name.",
    "switch_action_type": "Type produced or selected by the switch action.",
    "switch_action_reference_type": "Referenced type name used by the switch action.",
    "switch_action_scope": "Scope where the switch action applies.",
    "action_id": "Identifier of the switch action linked to this switch option.",
    "dependency_id": "Unique identifier of the dependency record.",
    "type": "Dependency data type (for example `uint`, `enum`, `object`, `bitfield`, `switch`).",
    "size": "Bit width for fixed-width dependency types.",
    "reference_type": "Referenced type name for complex dependency types.",
    "scope": "Scope where the dependency is available (for example `global` or `packet`).",
    "description": "Human-readable explanation of what this dependency represents.",
    "notes": "Additional technical notes for this dependency.",
    "endianness": "Byte order for numeric interpretation (`big` or `little`).",
    "object_ids": "List of object IDs associated with this dependency.",
    "switch_ids": "List of switch IDs associated with this dependency.",
    "impacted_parser_names": "Parser names impacted by this operation.",
    "impacted_configurations": "Configuration IDs impacted by this operation.",
    "impacted_object_ids": "Object IDs impacted by this operation.",
    "impacted_object_field_ids": "Object field IDs impacted by this operation.",
    "impacted_conditional_field_ids": "Conditional field IDs impacted by this operation.",
    "impacted_switch_ids": "Switch IDs impacted by this operation.",
    "impacted_switch_option_ids": "Switch option IDs impacted by this operation.",
    "impacted_bitfield_ids": "Bitfield IDs impacted by this operation.",
    "impacted_enum_ids": "Enum IDs impacted by this operation.",
}


def field_description_for_name(field_name: str) -> str:
    if field_name in EXPLICIT_FIELD_DESCRIPTIONS:
        return EXPLICIT_FIELD_DESCRIPTIONS[field_name]

    if field_name in RESOURCE_ARRAY_FIELD_DESCRIPTIONS:
        return RESOURCE_ARRAY_FIELD_DESCRIPTIONS[field_name]

    if field_name.startswith("num_"):
        resource = field_name[4:].replace("_", " ")
        return f"Total number of {resource} returned in this response."

    if field_name.startswith("impacted_"):
        affected = field_name[len("impacted_"):].replace("_", " ")
        return f"Set of impacted {affected} reported by this operation."

    if field_name.endswith("_ids"):
        related = field_name[:-4].replace("_", " ")
        return f"List of related {related} IDs."

    if field_name.endswith("_id"):
        related = field_name[:-3].replace("_", " ")
        return f"ID of the related {related} record."

    return f"Value for {field_name.replace('_', ' ')}."


def annotate_schema_descriptions(schema: dict[str, Any], *, field_name: str | None = None) -> None:
    if not isinstance(schema, dict):
        return

    if field_name and "description" not in schema:
        schema["description"] = field_description_for_name(field_name)
    if field_name == "enum_value" and schema.get("type") == "integer":
        schema.setdefault("minimum", 0)
        schema.setdefault("maximum", MAX_ENUM_VALUE)

    schema_type = schema.get("type")
    if isinstance(schema_type, list):
        if "object" in schema_type:
            schema_type = "object"
        elif "array" in schema_type:
            schema_type = "array"

    if schema_type == "object":
        properties = schema.get("properties", {})
        if isinstance(properties, dict):
            for child_name, child_schema in properties.items():
                if isinstance(child_schema, dict):
                    annotate_schema_descriptions(child_schema, field_name=child_name)
        additional = schema.get("additionalProperties")
        if isinstance(additional, dict):
            annotate_schema_descriptions(additional)

    if schema_type == "array":
        items = schema.get("items")
        if isinstance(items, dict):
            annotate_schema_descriptions(items)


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


def default_example_for_schema(schema: dict[str, Any]) -> Any:
    schema_type = schema.get("type")
    if schema_type == "object":
        return {}
    if schema_type == "array":
        return []
    if schema_type == "string":
        return ""
    if schema_type == "integer":
        return 0
    if schema_type == "number":
        return 0
    if schema_type == "boolean":
        return False
    return {}


BINARY_RESPONSE_PATHS: dict[tuple[str, str], str] = {
    ("get", "/parsers/{parser_id}/generate_il"): "application/zip",
}


def binary_response_content(content_type: str) -> dict[str, Any]:
    return {
        content_type: {
            "schema": {
                "type": "string",
                "format": "binary",
                "description": f"Binary {content_type} payload.",
            }
        }
    }


def response_block(method: str, path: str, sampled: SampledResponse | None = None) -> dict[str, dict[str, Any]]:
    sampled = sampled or {}
    responses: dict[str, dict[str, Any]] = {}
    success_statuses = default_success_statuses(method)
    if sampled:
        success_statuses = sorted(sampled.keys(), key=lambda value: int(value))

    binary_content_type = BINARY_RESPONSE_PATHS.get((method, path))

    for status in success_statuses:
        entry: dict[str, Any] = {"description": success_description(method, status)}
        if binary_content_type is not None and status == "200":
            entry["content"] = binary_response_content(binary_content_type)
        else:
            sample_for_status = sampled.get(status)
            if sample_for_status is not None:
                if sample_for_status.get("body") is not None:
                    sample_body = sample_for_status["body"]
                    sample_schema = infer_schema(sample_body)
                    annotate_schema_descriptions(sample_schema)
                    entry["content"] = json_content(sample_schema, sample_body)
            else:
                schema = default_success_schema(method, status)
                if schema is not None:
                    annotate_schema_descriptions(schema)
                    entry["content"] = json_content(schema, default_example_for_schema(schema))
        responses[status] = entry

    error_content = json_content(ERROR_RESPONSE_SCHEMA, {"error": "Human-readable message"})
    responses["400"] = {"description": "Invalid request", "content": error_content}
    responses["404"] = {"description": "Resource not found", "content": error_content}
    responses["500"] = {"description": "Server error", "content": error_content}
    return responses


def infer_schema(value: Any) -> dict[str, Any]:
    if value is None:
        return {"type": "null"}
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
            exemplar = next((item for item in value if item is not None), value[0])
            return {"type": "array", "items": infer_schema(exemplar)}
        return {"type": "array", "items": {"type": "string"}}
    if isinstance(value, dict):
        schema: dict[str, Any] = {
            "type": "object",
            "properties": {k: infer_schema(v) for k, v in value.items()},
            "additionalProperties": False,
        }
        if value:
            schema["required"] = list(value.keys())
        return schema
    return {"type": "string"}


def state_value_for_id_field(field: str, state: dict[str, Any]) -> int:
    mapping = {
        "parser_id": "parser_id",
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
        "value_id": "enum_value_id",
        "field_id": "object_field_id",
        "tuple_id": "conditional_tuple_id",
        "until_id": "until_conditional_id",
        "conditional_id": "conditional_field_id",
    }
    key = mapping.get(field, "")
    return int(state.get(key, 1))


def build_full_request_examples(state: dict[str, Any]) -> dict[tuple[str, str], dict[str, Any]]:
    seeded_parser = str(state.get("seed_parser_name", "ScalarSeedParser"))
    create_parser_name = str(state.get("create_parser_name", f"ScalarCreateParser_{ts()}"))

    parser_id = int(state.get("parser_id", 1))
    configuration_id = int(state.get("configuration_id", 1))
    enum_id = int(state.get("enum_id", 1))
    enum_value_id = int(state.get("enum_value_id", 1))
    bitfield_id = int(state.get("bitfield_id", 1))
    bitfield_field_id = int(state.get("bitfield_field_id", 1))
    object_id = int(state.get("object_id", 1))
    object_field_id = int(state.get("object_field_id", 1))
    input_id = int(state.get("input_id", 1))
    conditional_field_id = int(state.get("conditional_field_id", 1))
    conditional_tuple_id = int(state.get("conditional_tuple_id", 1))
    until_conditional_id = int(state.get("until_conditional_id", 1))
    switch_action_id = int(state.get("switch_action_id", 1))
    switch_option_id = int(state.get("switch_option_id", 1))
    switch_id = int(state.get("switch_id", 1))
    dependency_id = int(state.get("dependency_id", 1))
    port_tuple_id = int(state.get("port_tuple_id", 1))
    scope_id = int(state.get("scope_id", 1))
    user_type_id = int(state.get("user_type_id", 1))
    copyright_id = int(state.get("copyright_id", 1))

    parser_create = {
        "parser_name": create_parser_name,
        "configuration_id": configuration_id,
        "enum_ids": [enum_id],
        "object_ids": [object_id],
        "bitfield_ids": [bitfield_id],
        "switch_ids": [switch_id],
    }
    parser_update = {
        "parser_name": f"{seeded_parser}_Updated",
        "configuration_id": configuration_id,
        "enum_ids": [enum_id],
        "object_ids": [object_id],
        "bitfield_ids": [bitfield_id],
        "switch_ids": [switch_id],
    }

    configuration_create = {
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
        "user_type_ids": [user_type_id],
        "port_tuple_ids": [port_tuple_id],
        "copyright_id": copyright_id,
    }
    configuration_update = {
        "entry_point": "parse_updated",
        "uses_tcp": True,
        "uses_layer_2": False,
        "uses_udp": False,
        "ethernet_protocol_number": 2048,
        "version": "1.0.1",
        "short_description": "Updated short description",
        "long_description": "Updated long description for Scalar docs generation.",
        "conversion_file": "conversion_updated.py",
        "signature_file": "signature_updated.py",
        "gitignore": "*.cache",
        "user_type_ids": [user_type_id],
        "port_tuple_ids": [port_tuple_id],
        "copyright_id": copyright_id,
    }
    parser_configuration_create = dict(configuration_create)
    parser_configuration_update = {
        "configuration_id": configuration_id,
    }

    enum_create = {
        "enum_name": create_name("enum", state),
        "enum_reference": "RFC-TEST",
        "enum_notes": "Enum description",
        "enum_size": 8,
        "enum_endianness": "big",
        "scope_id": scope_id,
        "enum_value_ids": [enum_value_id],
    }
    enum_update = {
        "enum_name": "ScalarEnumUpdated",
        "enum_reference": "RFC-UPDATED",
        "enum_notes": "Updated enum description",
        "enum_size": 8,
        "enum_endianness": "little",
        "scope_id": scope_id,
        "enum_value_ids": [enum_value_id],
    }
    scoped_enum_create = dict(enum_create)
    scoped_enum_create["enum_name"] = f"{seeded_parser}_ScopedEnum"

    enum_value_create = {
        "enum_value_name": "OK",
        "enum_value": 1,
        "enum_log_value": "OK",
        "enum_value_note": "Enum value description",
    }
    enum_value_update = {
        "enum_value_name": "OK_UPDATED",
        "enum_value": 2,
        "enum_log_value": "OK_UPDATED",
        "enum_value_note": "Updated enum value description",
    }
    scoped_enum_value_create = dict(enum_value_create)
    scoped_enum_value_create["enum_value_name"] = "E_SCOPED"
    scoped_enum_value_create["enum_log_value"] = "Scoped value"

    bitfield_create = {
        "bitfield_name": create_name("bitfield", state),
        "bitfield_reference": "BitfieldRef",
        "bitfield_note": "Bitfield notes",
        "bitfield_size": 32,
        "bitfield_endianness": "big",
        "scope_id": scope_id,
        "bitfield_field_ids": [bitfield_field_id],
    }
    bitfield_update = {
        "bitfield_name": "ScalarBitfieldUpdated",
        "bitfield_reference": "BitfieldRefUpdated",
        "bitfield_note": "Updated bitfield notes",
        "bitfield_size": 32,
        "bitfield_endianness": "little",
        "scope_id": scope_id,
        "bitfield_field_ids": [bitfield_field_id],
    }
    scoped_bitfield_create = dict(bitfield_create)
    scoped_bitfield_create["bitfield_name"] = f"{seeded_parser}_ScopedBitfield"

    bitfield_field_create = {
        "bitfield_field_name": "ACK",
        "bitfield_field_description": "Ack bit",
        "bitfield_field_note": "Set when ACK is present",
        "bitfield_field_type": "uint",
        "bitfield_field_reference_type": "enum_ref",
        "bitfield_field_starting_bit": 0,
        "bitfield_field_ending_bit": 0,
    }
    bitfield_field_update = {
        "bitfield_field_name": "ACK_UPDATED",
        "bitfield_field_description": "Updated Ack bit",
        "bitfield_field_note": "Updated note",
        "bitfield_field_type": "uint",
        "bitfield_field_reference_type": "enum_ref_updated",
        "bitfield_field_starting_bit": 0,
        "bitfield_field_ending_bit": 1,
    }
    scoped_bitfield_field_create = dict(bitfield_field_create)
    scoped_bitfield_field_create["bitfield_field_name"] = "SCOPED_FLAG"
    scoped_bitfield_field_create["bitfield_field_starting_bit"] = 8
    scoped_bitfield_field_create["bitfield_field_ending_bit"] = 8

    object_create = {
        "object_name": create_name("object", state),
        "object_reference": "ObjectRef",
        "object_note": "Object notes",
        "log_independently": False,
        "log_with_parent": True,
        "endianness": "big",
        "scope_id": scope_id,
        "object_field_ids": [object_field_id],
    }
    object_update = {
        "object_name": "ScalarObjectUpdated",
        "object_reference": "ObjectRefUpdated",
        "object_note": "Updated object notes",
        "log_independently": True,
        "log_with_parent": False,
        "endianness": "little",
        "scope_id": scope_id,
        "object_field_ids": [object_field_id],
    }
    scoped_object_create = dict(object_create)
    scoped_object_create["object_name"] = f"{seeded_parser}_ScopedObject"

    object_field_create = {
        "object_field_offset": 0,
        "object_field_name": "field_a",
        "object_field_description": "Field description",
        "object_field_type": "uint",
        "object_field_size": 8,
        "object_field_notes": "Field notes",
        "object_field_reference_type": "enum_ref",
        "object_field_reference_scope": "global",
        "object_field_endianness": "big",
        "input_ids": [input_id],
        "conditional_field_ids": [conditional_field_id],
        "until_conditional_ids": [until_conditional_id],
    }
    object_field_update = {
        "object_field_offset": 1,
        "object_field_name": "field_a_updated",
        "object_field_description": "Updated field description",
        "object_field_type": "uint",
        "object_field_size": 16,
        "object_field_notes": "Updated field notes",
        "object_field_reference_type": "enum_ref_updated",
        "object_field_reference_scope": "packet",
        "object_field_endianness": "little",
        "input_ids": [input_id],
        "conditional_field_ids": [conditional_field_id],
        "until_conditional_ids": [until_conditional_id],
    }
    scoped_object_field_create = dict(object_field_create)
    scoped_object_field_create["object_field_name"] = "obj_field"

    input_create = {
        "source": "packet.length",
        "is_additional": False,
    }
    input_update = {
        "source": "packet.length_updated",
        "is_additional": True,
    }
    scoped_input_create = dict(input_create)
    scoped_input_create["source"] = "field.length"

    conditional_field_create = {
        "conditional_and": True,
        "conditional_or": False,
        "conditional_tuple_ids": [conditional_tuple_id],
    }
    conditional_field_update = {
        "conditional_and": False,
        "conditional_or": True,
        "conditional_tuple_ids": [conditional_tuple_id],
    }
    scoped_conditional_field_create = dict(conditional_field_create)

    conditional_tuple_create = {
        "indicator": "flag",
        "operator": "==",
        "value": 1,
    }
    conditional_tuple_update = {
        "indicator": "flag_updated",
        "operator": "!=",
        "value": 2,
    }
    scoped_conditional_tuple_create = dict(conditional_tuple_create)

    until_conditional_create = {
        "condition_type": "size",
        "indicator": "length",
        "minus": 1,
    }
    until_conditional_update = {
        "condition_type": "size",
        "indicator": "length_updated",
        "minus": 0,
    }
    scoped_until_conditional_create = dict(until_conditional_create)

    switch_action_create = {
        "switch_action_name": create_name("switch_action", state),
        "switch_action_type": "uint",
        "switch_action_reference_type": "uint",
        "switch_action_scope": "global",
    }
    switch_action_update = {
        "switch_action_name": "ScalarActionUpdated",
        "switch_action_type": "enum",
        "switch_action_reference_type": "status_enum",
        "switch_action_scope": "packet",
    }

    switch_option_create = {
        "switch_option_value": "1",
        "action_id": switch_action_id,
    }
    switch_option_update = {
        "switch_option_value": "2",
        "action_id": switch_action_id,
    }
    scoped_switch_option_create = {
        "switch_option_value": "7",
        "action_id": switch_action_id,
    }

    switch_create = {
        "switch_name": create_name("switch", state),
        "scope_id": scope_id,
        "switch_option_ids": [switch_option_id],
    }
    switch_update = {
        "switch_name": "ScalarSwitchUpdated",
        "scope_id": scope_id,
        "switch_option_ids": [switch_option_id],
    }
    scoped_switch_create = dict(switch_create)
    scoped_switch_create["switch_name"] = f"{seeded_parser}_ScopedSwitch"

    dependency_create = {
        "name": create_name("dependency", state),
        "type": "uint",
        "size": 8,
        "reference_type": "enum_ref",
        "scope": "global",
        "description": "Dependency description",
        "notes": "Dependency notes",
        "endianness": "big",
    }
    dependency_update = {
        "name": "scalar_dependency_updated",
        "type": "uint",
        "size": 16,
        "reference_type": "enum_ref_updated",
        "scope": "packet",
        "description": "Updated dependency description",
        "notes": "Updated dependency notes",
        "endianness": "little",
    }

    port_tuple_create = {
        "tcp_or_udp": "tcp",
        "number": 443,
    }
    port_tuple_update = {
        "tcp_or_udp": "udp",
        "number": 53,
    }
    scoped_port_tuple_create = {
        "tcp_or_udp": "tcp",
        "number": 8443,
    }

    scope_create = {
        "name": create_name("scope", state),
    }
    scope_update = {
        "name": "scalar_scope_updated",
    }
    scoped_scope_create = {
        "name": "configuration_scope",
    }

    user_type_create = {
        "type_name": create_name("user_type", state),
        "function_name": "to_uint",
        "return_type": "uint",
    }
    user_type_update = {
        "type_name": "scalar_user_type_updated",
        "function_name": "to_uint",
        "return_type": "uint",
    }
    scoped_user_type_create = {
        "type_name": "configuration_user_type",
        "function_name": "to_uint",
        "return_type": "uint",
    }

    copyright_create = {
        "copyright_holder_name": "Parsnip",
        "copyright_contact_email": "parsnip@example.com",
        "license": "Apache-2.0",
    }
    copyright_update = {
        "copyright_holder_name": "Parsnip Updated",
        "copyright_contact_email": "parsnip@example.com",
        "license": "Apache-2.0",
    }
    scoped_copyright_create = {
        "copyright_holder_name": "Parsnip Config",
        "copyright_contact_email": "parsnip@example.com",
        "license": "Apache-2.0",
    }

    return {
        ("post", "/parsers"): parser_create,
        ("put", "/parsers/{parser_id}"): parser_update,
        ("post", "/configurations"): configuration_create,
        ("put", "/configurations/{configuration_id}"): configuration_update,
        ("post", "/parsers/{parser_id}/configuration"): parser_configuration_create,
        ("put", "/parsers/{parser_id}/configuration"): parser_configuration_update,
        ("post", "/enums"): enum_create,
        ("put", "/enums/{enum_id}"): enum_update,
        ("post", "/parsers/{parser_id}/enums"): scoped_enum_create,
        ("post", "/enum_values"): enum_value_create,
        ("put", "/enum_values/{value_id}"): enum_value_update,
        ("post", "/enums/{enum_id}/enum_values"): scoped_enum_value_create,
        ("post", "/bitfields"): bitfield_create,
        ("put", "/bitfields/{bitfield_id}"): bitfield_update,
        ("post", "/parsers/{parser_id}/bitfields"): scoped_bitfield_create,
        ("post", "/bitfield_fields"): bitfield_field_create,
        ("put", "/bitfield_fields/{field_id}"): bitfield_field_update,
        ("post", "/bitfields/{bitfield_id}/bitfield_fields"): scoped_bitfield_field_create,
        ("post", "/objects"): object_create,
        ("put", "/objects/{object_id}"): object_update,
        ("post", "/parsers/{parser_id}/objects"): scoped_object_create,
        ("post", "/object_fields"): object_field_create,
        ("put", "/object_fields/{field_id}"): object_field_update,
        ("post", "/objects/{object_id}/object_fields"): scoped_object_field_create,
        ("post", "/inputs"): input_create,
        ("put", "/inputs/{input_id}"): input_update,
        ("post", "/object_fields/{field_id}/inputs"): scoped_input_create,
        ("post", "/conditional_fields"): conditional_field_create,
        ("put", "/conditional_fields/{conditional_id}"): conditional_field_update,
        ("post", "/object_fields/{field_id}/conditional_fields"): scoped_conditional_field_create,
        ("post", "/conditional_tuples"): conditional_tuple_create,
        ("put", "/conditional_tuples/{tuple_id}"): conditional_tuple_update,
        ("post", "/conditional_fields/{conditional_id}/conditional_tuples"): scoped_conditional_tuple_create,
        ("post", "/until_conditionals"): until_conditional_create,
        ("put", "/until_conditionals/{until_id}"): until_conditional_update,
        ("post", "/object_fields/{field_id}/until_conditionals"): scoped_until_conditional_create,
        ("post", "/switch_actions"): switch_action_create,
        ("put", "/switch_actions/{action_id}"): switch_action_update,
        ("post", "/switch_options"): switch_option_create,
        ("put", "/switch_options/{option_id}"): switch_option_update,
        ("post", "/switches"): switch_create,
        ("put", "/switches/{switch_id}"): switch_update,
        ("post", "/parsers/{parser_id}/switches"): scoped_switch_create,
        ("post", "/switches/{switch_id}/switch_options"): scoped_switch_option_create,
        ("post", "/dependencies"): dependency_create,
        ("put", "/dependencies/{dependency_id}"): dependency_update,
        ("post", "/port_tuples"): port_tuple_create,
        ("put", "/port_tuples/{port_tuple_id}"): port_tuple_update,
        ("post", "/configurations/{configuration_id}/port_tuples"): scoped_port_tuple_create,
        ("post", "/scopes"): scope_create,
        ("put", "/scopes/{scope_id}"): scope_update,
        ("post", "/configurations/{configuration_id}/scopes"): scoped_scope_create,
        ("post", "/user_types"): user_type_create,
        ("put", "/user_types/{user_type_id}"): user_type_update,
        ("post", "/configurations/{configuration_id}/user_types"): scoped_user_type_create,
        ("post", "/copyright_entries"): copyright_create,
        ("put", "/copyright_entries/{copyright_id}"): copyright_update,
        ("post", "/configurations/{configuration_id}/copyright_entries"): scoped_copyright_create,
    }


def enrich_body_specs(body_specs: dict[tuple[str, str], BodySpec], state: dict[str, Any]) -> dict[tuple[str, str], BodySpec]:
    full_examples = build_full_request_examples(state)
    enriched: dict[tuple[str, str], BodySpec] = {}

    for key, spec in body_specs.items():
        updated = dict(spec)
        full_example = full_examples.get(key)
        if full_example is not None:
            merged_example = dict(full_example)
            current_example = updated.get("example")
            if isinstance(current_example, dict):
                merged_example.update(current_example)
            updated["example"] = merged_example
        enriched[key] = updated

    return enriched


def build_body_specs(state: dict[str, Any]) -> dict[tuple[str, str], BodySpec]:
    seeded_parser = str(state.get("seed_parser_name"))
    configuration_required = ["entry_point", "uses_tcp", "uses_layer_2", "uses_udp", "version"]
    enum_required = ["enum_name", "enum_reference", "enum_notes", "enum_size", "enum_endianness"]
    enum_value_required = ["enum_value_name", "enum_value", "enum_log_value", "enum_value_note"]
    bitfield_required = [
        "bitfield_name",
        "bitfield_size",
        "bitfield_endianness",
        "bitfield_reference",
        "bitfield_note",
    ]
    bitfield_field_required = [
        "bitfield_field_name",
        "bitfield_field_description",
        "bitfield_field_note",
        "bitfield_field_type",
        "bitfield_field_reference_type",
        "bitfield_field_starting_bit",
        "bitfield_field_ending_bit",
    ]
    object_required = [
        "object_name",
        "object_reference",
        "object_note",
        "log_independently",
        "log_with_parent",
    ]
    conditional_field_create_required = [
        "conditional_and",
        "conditional_or",
        "conditional_tuple_ids",
    ]
    user_type_required = ["type_name", "function_name", "return_type"]
    specs = {
        ("post", "/parsers"): {
            "required": ["parser_name"],
            "example": {"parser_name": str(state.get("create_parser_name"))},
        },
        ("put", "/parsers/{parser_id}"): {
            "required": ["parser_name"],
            "example": {"parser_name": f"{seeded_parser}_Updated"},
        },
        ("post", "/configurations"): {
            "required": configuration_required,
            "example": {
                "entry_point": "parse",
                "uses_tcp": True,
                "uses_layer_2": False,
                "uses_udp": False,
                "version": "1.0.0",
            },
        },
        ("put", "/configurations/{configuration_id}"): {
            "required": configuration_required,
            "example": {
                "entry_point": "parse_updated",
                "uses_tcp": True,
                "uses_layer_2": False,
                "uses_udp": False,
                "version": "1.0.1",
            },
        },
        ("post", "/parsers/{parser_id}/configuration"): {
            "required": configuration_required,
            "example": {
                "entry_point": "parse",
                "uses_tcp": True,
                "uses_layer_2": False,
                "uses_udp": False,
                "version": "1.0.0",
            },
        },
        ("put", "/parsers/{parser_id}/configuration"): {
            "required": ["configuration_id"],
            "example": {
                "configuration_id": int(state.get("configuration_id", 1)),
            },
        },
        ("post", "/enums"): {
            "required": enum_required,
            "example": {
                "enum_name": create_name("enum", state),
                "enum_reference": "RFC-TEST",
                "enum_notes": "Enum description",
                "enum_size": 8,
                "enum_endianness": "big",
                "scope_id": int(state.get("scope_id", 1)),
            },
        },
        ("put", "/enums/{enum_id}"): {
            "required": enum_required,
            "example": {
                "enum_name": "ScalarEnumUpdated",
                "enum_reference": "RFC-UPDATED",
                "enum_notes": "Updated enum description",
                "enum_size": 8,
                "enum_endianness": "little",
                "scope_id": int(state.get("scope_id", 1)),
            },
        },
        ("post", "/parsers/{parser_id}/enums"): {
            "required": enum_required,
            "example": {
                "enum_name": f"{seeded_parser}_ScopedEnum",
                "enum_reference": "RFC-TEST",
                "enum_notes": "Enum description",
                "enum_size": 8,
                "enum_endianness": "big",
                "scope_id": int(state.get("scope_id", 1)),
            },
        },
        ("post", "/enum_values"): {
            "required": enum_value_required,
            "example": {
                "enum_value_name": "OK",
                "enum_value": 1,
                "enum_log_value": "OK",
                "enum_value_note": "Enum value description",
            },
        },
        ("put", "/enum_values/{value_id}"): {
            "required": enum_value_required,
            "example": {
                "enum_value_name": "OK_UPDATED",
                "enum_value": 2,
                "enum_log_value": "OK_UPDATED",
                "enum_value_note": "Updated enum value description",
            },
        },
        ("post", "/enums/{enum_id}/enum_values"): {
            "required": enum_value_required,
            "example": {
                "enum_value_name": "E_SCOPED",
                "enum_value": 3,
                "enum_log_value": "Scoped value",
                "enum_value_note": "Scoped enum value description",
            },
        },
        ("post", "/bitfields"): {
            "required": bitfield_required,
            "example": {
                "bitfield_name": create_name("bitfield", state),
                "bitfield_reference": "BitfieldRef",
                "bitfield_note": "Bitfield notes",
                "bitfield_size": 32,
                "bitfield_endianness": "big",
                "scope_id": int(state.get("scope_id", 1)),
            },
        },
        ("put", "/bitfields/{bitfield_id}"): {
            "required": bitfield_required,
            "example": {
                "bitfield_name": "ScalarBitfieldUpdated",
                "bitfield_reference": "BitfieldRefUpdated",
                "bitfield_note": "Updated bitfield notes",
                "bitfield_size": 32,
                "bitfield_endianness": "little",
                "scope_id": int(state.get("scope_id", 1)),
            },
        },
        ("post", "/parsers/{parser_id}/bitfields"): {
            "required": bitfield_required,
            "example": {
                "bitfield_name": f"{seeded_parser}_ScopedBitfield",
                "bitfield_reference": "BitfieldRef",
                "bitfield_note": "Bitfield notes",
                "bitfield_size": 32,
                "bitfield_endianness": "big",
                "scope_id": int(state.get("scope_id", 1)),
            },
        },
        ("post", "/bitfield_fields"): {
            "required": bitfield_field_required,
            "example": {
                "bitfield_field_name": "ACK",
                "bitfield_field_description": "Ack bit",
                "bitfield_field_note": "Set when ACK is present",
                "bitfield_field_type": "uint",
                "bitfield_field_reference_type": "enum_ref",
                "bitfield_field_starting_bit": 0,
                "bitfield_field_ending_bit": 0,
            },
        },
        ("put", "/bitfield_fields/{field_id}"): {
            "required": bitfield_field_required,
            "example": {
                "bitfield_field_name": "ACK_UPDATED",
                "bitfield_field_description": "Updated Ack bit",
                "bitfield_field_note": "Updated note",
                "bitfield_field_type": "uint",
                "bitfield_field_reference_type": "enum_ref_updated",
                "bitfield_field_starting_bit": 0,
                "bitfield_field_ending_bit": 1,
            },
        },
        ("post", "/bitfields/{bitfield_id}/bitfield_fields"): {
            "required": bitfield_field_required,
            "example": {
                "bitfield_field_name": "SCOPED_FLAG",
                "bitfield_field_description": "Scoped flag",
                "bitfield_field_note": "Scoped note",
                "bitfield_field_type": "uint",
                "bitfield_field_reference_type": "enum_ref",
                "bitfield_field_starting_bit": 8,
                "bitfield_field_ending_bit": 8,
            },
        },
        ("post", "/objects"): {
            "required": object_required,
            "example": {
                "object_name": create_name("object", state),
                "object_reference": "ObjectRef",
                "object_note": "Object notes",
                "log_independently": False,
                "log_with_parent": True,
                "scope_id": int(state.get("scope_id", 1)),
            },
        },
        ("put", "/objects/{object_id}"): {
            "required": [],
            "example": {
                "object_name": "ScalarObjectUpdated",
                "object_reference": "ObjectRefUpdated",
                "object_note": "Updated object notes",
                "log_independently": True,
                "log_with_parent": False,
                "scope_id": int(state.get("scope_id", 1)),
            },
        },
        ("post", "/parsers/{parser_id}/objects"): {
            "required": object_required,
            "example": {
                "object_name": f"{seeded_parser}_ScopedObject",
                "object_reference": "ObjectRef",
                "object_note": "Object notes",
                "log_independently": False,
                "log_with_parent": True,
                "scope_id": int(state.get("scope_id", 1)),
            },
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
            "required": conditional_field_create_required,
            "example": {
                "conditional_and": True,
                "conditional_or": False,
                "conditional_tuple_ids": [int(state.get("conditional_tuple_id", 1))],
            },
        },
        ("put", "/conditional_fields/{conditional_id}"): {
            "required": ["conditional_and", "conditional_or"],
            "example": {
                "conditional_and": False,
                "conditional_or": True,
                "conditional_tuple_ids": [int(state.get("conditional_tuple_id", 1))],
            },
        },
        ("post", "/object_fields/{field_id}/conditional_fields"): {
            "required": conditional_field_create_required,
            "example": {
                "conditional_and": True,
                "conditional_or": False,
                "conditional_tuple_ids": [int(state.get("conditional_tuple_id", 1))],
            },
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
            "required": ["condition_type", "indicator"],
            "example": {"condition_type": "size", "indicator": "length", "minus": 1},
        },
        ("put", "/until_conditionals/{until_id}"): {
            "required": ["condition_type", "indicator"],
            "example": {"condition_type": "size", "indicator": "length_updated", "minus": 0},
        },
        ("post", "/object_fields/{field_id}/until_conditionals"): {
            "required": ["condition_type", "indicator"],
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
            "required": ["switch_option_value", "action_id"],
            "example": {"switch_option_value": "2", "action_id": int(state.get("switch_action_id", 1))},
        },
        ("post", "/switches"): {
            "required": ["switch_name", "switch_option_ids"],
            "example": {
                "switch_name": create_name("switch", state),
                "scope_id": int(state.get("scope_id", 1)),
                "switch_option_ids": [int(state.get("switch_option_id", 1))],
            },
        },
        ("put", "/switches/{switch_id}"): {
            "required": [],
            "example": {"switch_name": "ScalarSwitchUpdated", "scope_id": int(state.get("scope_id", 1))},
        },
        ("post", "/parsers/{parser_id}/switches"): {
            "required": ["switch_name", "switch_option_ids"],
            "example": {
                "switch_name": f"{seeded_parser}_ScopedSwitch",
                "scope_id": int(state.get("scope_id", 1)),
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
        ("put", "/port_tuples/{port_tuple_id}"): {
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
        ("put", "/scopes/{scope_id}"): {
            "required": ["name"],
            "example": {"name": "scalar_scope_updated"},
        },
        ("post", "/configurations/{configuration_id}/scopes"): {
            "required": ["name"],
            "example": {"name": "configuration_scope"},
        },
        ("post", "/user_types"): {
            "required": user_type_required,
            "example": {"type_name": create_name("user_type", state), "function_name": "to_uint", "return_type": "uint"},
        },
        ("put", "/user_types/{user_type_id}"): {
            "required": user_type_required,
            "example": {"type_name": "scalar_user_type_updated", "function_name": "to_uint", "return_type": "uint"},
        },
        ("post", "/configurations/{configuration_id}/user_types"): {
            "required": user_type_required,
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
        ("put", "/copyright_entries/{copyright_id}"): {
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
        ("post", "/switch_actions/{action_id}/inputs"): {
            "required": ["source"],
            "example": {"source": "packet.length", "is_additional": False},
        },
        ("delete", "/switch_actions/{action_id}/inputs"): {
            "required": ["input_id"],
            "example": {"input_id": int(state.get("switch_action_input_id", 1))},
        },
        ("post", "/object_fields/{field_id}/upsert-advanced"): {
            "required": [],
            "example": {
                "inputs": [{"source": "field.length", "is_additional": False}],
                "conditional": {
                    "logic": "AND",
                    "tuples": [{"indicator": "flag", "operator": "==", "value": 1}],
                },
                "until": {"condition_type": "size", "indicator": "length", "minus": 1},
            },
        },
        ("post", "/switches/{switch_id}/upsert-tree"): {
            "required": ["switch_name"],
            "example": {
                "switch_name": f"{seeded_parser}_ScopedSwitch",
                "selected_enum_name": None,
                "selected_dependency_name": None,
                "additional_dependencies": [],
                "options": [
                    {
                        "switch_option_value": "1",
                        "action_name": "parse_first",
                        "action_type": "uint",
                        "reference_type": None,
                        "reference_scope": None,
                        "action_size": 8,
                        "element_type": None,
                        "inputs": [],
                    }
                ],
                "default_action": {
                    "action_name": "parse_default",
                    "action_type": "uint",
                    "reference_type": None,
                    "reference_scope": None,
                    "action_size": 8,
                    "element_type": None,
                    "inputs": [],
                },
            },
        },
        ("post", "/parsers/import"): {
            "required": ["file"],
            "content_type": "multipart/form-data",
            "example": {
                "file": state.get("parsers_import_bundle_path") or "path/to/parser.pil",
                "on_conflict": "rename",
            },
            "schema_overrides": {
                "type": "object",
                "properties": {
                    "file": {
                        "type": "string",
                        "format": "binary",
                        "description": "Zipped .pil bundle produced by /parsers/{parser_id}/generate_il.",
                    },
                    "on_conflict": {
                        "type": "string",
                        "enum": ["error", "rename", "replace"],
                        "description": "Strategy when a parser with the same name exists.",
                    },
                    "parser_name": {
                        "type": "string",
                        "description": "Optional override for the imported parser's name.",
                    },
                },
                "required": ["file"],
            },
        },
    }
    return enrich_body_specs(specs, state)


def path_param_example(name: str, path: str, method: str, state: dict[str, Any]) -> Any:
    if name == "parser_id" and method == "post" and path == "/parsers/{parser_id}/configuration":
        return int(state.get("configless_parser_id", state.get("parser_id", 1)))

    if name in {
        "parser_id",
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
        "port_tuple_id",
        "scope_id",
        "user_type_id",
        "copyright_id",
    }:
        return state_value_for_id_field(name, state)

    if name == "field_id":
        if path.startswith("/bitfield_fields/"):
            return int(state.get("bitfield_field_id", 1))
        return int(state.get("object_field_id", 1))

    return "example"


RESOURCE_LABELS: dict[str, tuple[str, str]] = {
    "parsers": ("parser", "parsers"),
    "configurations": ("configuration", "configurations"),
    "configuration": ("configuration", "configuration"),
    "enums": ("enum", "enums"),
    "enum_values": ("enum value", "enum values"),
    "bitfields": ("bitfield", "bitfields"),
    "bitfield_fields": ("bitfield field", "bitfield fields"),
    "objects": ("object", "objects"),
    "object_fields": ("object field", "object fields"),
    "inputs": ("input", "inputs"),
    "conditional_fields": ("conditional field", "conditional fields"),
    "conditional_tuples": ("conditional tuple", "conditional tuples"),
    "until_conditionals": ("until conditional", "until conditionals"),
    "switches": ("switch", "switches"),
    "switch_options": ("switch option", "switch options"),
    "switch_actions": ("switch action", "switch actions"),
    "switch_action": ("switch action", "switch action"),
    "dependencies": ("dependency", "dependencies"),
    "port_tuples": ("port tuple", "port tuples"),
    "scopes": ("scope", "scopes"),
    "user_types": ("user type", "user types"),
    "copyright_entries": ("copyright entry", "copyright entries"),
}

SINGULAR_ASSOCIATION_SEGMENTS = {"configuration", "switch_action"}


def resource_label(segment: str) -> tuple[str, str]:
    return RESOURCE_LABELS.get(segment, (segment.replace("_", " "), segment.replace("_", " ")))


def static_path_segments(path: str) -> list[str]:
    return [segment for segment in path.strip("/").split("/") if segment and not segment.startswith("{")]


def param_count(path: str) -> int:
    return sum(1 for segment in path.strip("/").split("/") if segment.startswith("{"))


def operation_description(method: str, path: str) -> str:
    if path == "/":
        return "The front gate to the API, this is. (Retrieve the API root banner and quick links.)"
    if path == "/health":
        return "Healthy, the service is. (Retrieve the service health status.)"

    segments = static_path_segments(path)
    params = param_count(path)
    if not segments:
        return "Know this route, you will. (Describe the purpose of this endpoint.)"

    if len(segments) == 1 and params == 0:
        singular, plural = resource_label(segments[0])
        if method == "get":
            return f"All {plural}, list you will. (List all {plural}.)"
        if method == "post":
            return f"A new {singular}, create you shall. (Create a new {singular}.)"

    if len(segments) == 1 and params == 1:
        singular, _ = resource_label(segments[0])
        if method == "get":
            return f"This {singular}, inspect you may. (Retrieve the {singular} by ID.)"
        if method == "put":
            return f"This {singular}, update you must. (Update the {singular} by ID.)"
        if method == "delete":
            return f"Gone, this {singular} shall be. (Delete the {singular} by ID.)"

    if len(segments) == 2 and params == 1:
        parent_singular, _ = resource_label(segments[0])
        child_singular, child_plural = resource_label(segments[1])
        if segments[1] in SINGULAR_ASSOCIATION_SEGMENTS:
            if method == "get":
                return (
                    f"The {child_singular} of this {parent_singular}, reveal it does. "
                    f"(Retrieve the {child_singular} associated with the {parent_singular}.)"
                )
            if method == "post":
                return (
                    f"For this {parent_singular}, a new {child_singular} you forge. "
                    f"(Create a new {child_singular} and associate it with the {parent_singular}.)"
                )
            if method == "put":
                return (
                    f"To this {parent_singular}, an existing {child_singular} you attach. "
                    f"(Associate an existing {child_singular} with the {parent_singular}.)"
                )
            if method == "delete":
                return (
                    f"From this {parent_singular}, the {child_singular} you detach. "
                    f"(Remove the associated {child_singular} from the {parent_singular}.)"
                )
        else:
            if method == "get":
                return (
                    f"{child_plural.capitalize()} linked to this {parent_singular}, see you will. "
                    f"(List the {child_plural} associated with the {parent_singular}.)"
                )
            if method == "post":
                return (
                    f"For this {parent_singular}, a new {child_singular} you forge. "
                    f"(Create a new {child_singular} and associate it with the {parent_singular}.)"
                )
            if method == "put":
                return (
                    f"To this {parent_singular}, an existing {child_singular} you bind. "
                    f"(Associate an existing {child_singular} with the {parent_singular}.)"
                )
            if method == "delete":
                return (
                    f"From this {parent_singular}, a {child_singular} you unbind. "
                    f"(Remove the {child_singular} association from the {parent_singular}.)"
                )

    return "Clear, the path is not yet. (Perform the documented operation for this endpoint.)"


def build_request_body(spec: BodySpec) -> dict[str, Any]:
    example = spec["example"]
    schema_override = spec.get("schema_overrides")
    if schema_override is not None:
        schema = schema_override
    else:
        schema = infer_schema(example)
        required_fields = spec.get("required", [])
        if isinstance(example, dict) and schema.get("type") == "object":
            schema["required"] = required_fields
        annotate_schema_descriptions(schema)

    body_required = spec.get("body_required")
    if body_required is None:
        body_required = bool(spec.get("required", []))

    content_type = spec.get("content_type", "application/json")

    return {
        "required": bool(body_required),
        "content": {
            content_type: {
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
    seed_script = ROOT_DIR / "tooling" / "seed_scalar_examples.py"
    spec = importlib.util.spec_from_file_location("seed_scalar_examples", seed_script)
    if spec is None or spec.loader is None:
        raise RuntimeError(f"Unable to load seed script: {seed_script}")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def build_multipart_request(spec: BodySpec, state: dict[str, Any]) -> tuple[dict, dict] | None:
    """Translate a spec carrying content_type=multipart/form-data into the
    (files, data) pair `requests` expects. Returns None if the referenced
    upload payload is missing so callers can skip the sample cleanly."""
    example = spec.get("example") or {}
    files: dict[str, Any] = {}
    data: dict[str, Any] = {}
    bundle_path = state.get("parsers_import_bundle_path")
    if bundle_path:
        path = Path(bundle_path)
        if path.exists():
            files["file"] = (path.name, path.read_bytes(), "application/zip")
    for key, value in example.items():
        if key == "file":
            continue
        if value is None:
            continue
        data[key] = value
    if not files:
        return None
    return files, data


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
        normalized_items = [normalize_sample_value(item) for item in value]

        def non_null_score(item: Any) -> int:
            if item is None:
                return 0
            if isinstance(item, dict):
                return sum(non_null_score(v) for v in item.values())
            if isinstance(item, list):
                return sum(non_null_score(v) for v in item)
            return 1

        representative = max(normalized_items, key=non_null_score)
        return [representative]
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
        if (method, path) in EXTERNAL_SAMPLE_OPERATIONS:
            print(
                f"[openapi-sample] SKIP {method.upper()} {path}: compiler service unavailable in docs sampling",
                file=sys.stderr,
            )
            continue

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
        spec = None
        if method in {"post", "put", "patch", "delete"}:
            spec = body_spec_for(method, path, body_specs, state)
            if spec is not None:
                body = spec.get("example")

        multipart_payload = None
        if spec is not None and spec.get("content_type") == "multipart/form-data":
            multipart_payload = build_multipart_request(spec, state)
            if multipart_payload is None:
                print(
                    f"[openapi-sample] SKIP {method.upper()} {path}: multipart upload payload unavailable",
                    file=sys.stderr,
                )
                continue

        try:
            if multipart_payload is not None:
                files, data = multipart_payload
                response = requests.request(
                    method.upper(),
                    api_base_url.rstrip("/") + request_path,
                    files=files,
                    data=data,
                    timeout=25,
                )
            else:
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
                "responses": response_block(method, path, sampled_success.get((method, path))),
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
