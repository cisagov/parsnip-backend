#!/usr/bin/env python3
"""Generate an OpenAPI 3.1 spec from the Flask route map."""

from __future__ import annotations

import argparse
import json
import re
import sys
from datetime import date
from pathlib import Path


ROOT_DIR = Path(__file__).resolve().parents[1]
API_DIR = ROOT_DIR / "api"

if str(API_DIR) not in sys.path:
    sys.path.insert(0, str(API_DIR))

from api import app  # noqa: E402


HTTP_METHOD_ORDER = ["get", "post", "put", "patch", "delete"]
ROUTE_METHODS = {"GET", "POST", "PUT", "PATCH", "DELETE"}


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
            **base,
        }
    if method == "delete":
        return {
            "204": {"description": "Deleted"},
            "200": {"description": "Deleted with JSON payload", "content": json_content},
            **base,
        }
    return {"200": {"description": "Success", "content": json_content}}


def add_request_body_if_needed(operation: dict[str, object], method: str) -> None:
    if method not in {"post", "put", "patch", "delete"}:
        return

    operation["requestBody"] = {
        "required": method in {"post", "put"},
        "content": {
            "application/json": {
                "schema": {
                    "type": "object",
                    "additionalProperties": True,
                }
            }
        },
    }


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
                "operationId": f"{rule.endpoint}_{method}",
                "tags": [tag],
                "responses": response_block(method),
            }
            if params:
                operation["parameters"] = params
            add_request_body_if_needed(operation, method)
            item[method] = operation

    tags = [{"name": name} for name in sorted(tags_seen.keys())]

    return {
        "openapi": "3.1.0",
        "info": {
            "title": "Parsnip Backend API",
            "version": "2026.03",
            "description": (
                "Scalar API reference generated from Flask routes. "
                "For strict request/response field contracts, use /guides/request-response-forms "
                "and /guides/api-contract-notes in the docs site."
            ),
            "x-generated-on": str(date.today()),
        },
        "servers": [
            {"url": api_base_url, "description": "Configured API base URL"},
            {"url": "http://localhost:5000", "description": "Default local development API"},
        ],
        "tags": tags,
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

