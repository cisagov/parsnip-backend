#!/usr/bin/env python3
"""Audit docs/openapi.json against the live Flask route map."""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parents[1]
API_DIR = ROOT_DIR / "api"

if str(API_DIR) not in sys.path:
    sys.path.insert(0, str(API_DIR))

from api import app  # noqa: E402


ROUTE_METHODS = {"GET", "POST", "PUT", "PATCH", "DELETE"}


def normalize_path(flask_rule: str) -> tuple[str, list[dict]]:
    params: list[dict] = []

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

    return re.sub(r"<(?:(\w+):)?(\w+)>", repl, flask_rule), params


def expected_operations() -> set[tuple[str, str]]:
    ops: set[tuple[str, str]] = set()
    for rule in app.url_map.iter_rules():
        if rule.endpoint == "static":
            continue
        path, _ = normalize_path(rule.rule)
        for method in rule.methods:
            if method in ROUTE_METHODS:
                ops.add((method.lower(), path))
    return ops


def spec_operations(spec: dict) -> set[tuple[str, str]]:
    ops: set[tuple[str, str]] = set()
    for path, item in spec.get("paths", {}).items():
        for method in item.keys():
            ops.add((method.lower(), path))
    return ops


def audit(spec: dict) -> list[str]:
    errors: list[str] = []
    expected = expected_operations()
    actual = spec_operations(spec)

    missing = sorted(expected - actual)
    extra = sorted(actual - expected)
    if missing:
        errors.append(f"Missing operations in OpenAPI: {len(missing)}")
        errors.extend([f"  - {m.upper()} {p}" for m, p in missing[:20]])
    if extra:
        errors.append(f"Extra operations in OpenAPI: {len(extra)}")
        errors.extend([f"  - {m.upper()} {p}" for m, p in extra[:20]])

    for path, item in spec.get("paths", {}).items():
        for method, op in item.items():
            if not isinstance(op, dict):
                continue
            responses = op.get("responses", {})
            if not isinstance(responses, dict):
                errors.append(f"{method.upper()} {path}: responses missing/invalid")
                continue

            success_codes = [code for code in responses.keys() if code.startswith("2")]
            if not success_codes:
                errors.append(f"{method.upper()} {path}: no 2xx responses declared")
                continue

            for code in success_codes:
                if code == "204":
                    continue
                resp = responses.get(code, {})
                content_map = resp.get("content", {})
                if not content_map:
                    errors.append(f"{method.upper()} {path} {code}: missing response content")
                    continue
                json_content = content_map.get("application/json")
                if json_content is not None:
                    if "schema" not in json_content:
                        errors.append(f"{method.upper()} {path} {code}: missing json schema")
                    if "example" not in json_content:
                        errors.append(f"{method.upper()} {path} {code}: missing json example")
                else:
                    # Non-JSON responses (e.g. application/zip for .pil exports)
                    # just need a schema declared on whatever content-type they use.
                    for ct, payload in content_map.items():
                        if "schema" not in payload:
                            errors.append(f"{method.upper()} {path} {code}: missing {ct} schema")

            for code in ("400", "404", "500"):
                resp = responses.get(code)
                if not resp:
                    errors.append(f"{method.upper()} {path}: missing {code} error response")
                    continue
                schema = (
                    resp.get("content", {})
                    .get("application/json", {})
                    .get("schema", {})
                )
                if "properties" not in schema or "error" not in schema.get("properties", {}):
                    errors.append(f"{method.upper()} {path} {code}: error schema missing `error` property")

    return errors


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Audit OpenAPI doc consistency")
    parser.add_argument("--openapi", default=str(ROOT_DIR / "docs" / "openapi.json"))
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    spec = json.loads(Path(args.openapi).read_text(encoding="utf-8"))
    errors = audit(spec)
    if errors:
        print(f"[openapi-audit] FAILED with {len(errors)} issues")
        for err in errors:
            print(f"[openapi-audit] {err}")
        return 1
    print("[openapi-audit] PASSED")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
