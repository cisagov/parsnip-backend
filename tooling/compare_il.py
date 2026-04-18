#!/usr/bin/env python3
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any


SCOPE_ORDER = ["general", "common_commands", "universal_commands"]
ENTITY_ORDER = {
    "enums.json": "enum",
    "bitfields.json": "bitfield",
    "objects.json": "object",
    "switches.json": "switch",
}


def _scope_sort_key(name: str) -> tuple[int, str]:
    try:
        return (SCOPE_ORDER.index(name), name)
    except ValueError:
        return (len(SCOPE_ORDER), name)


def _sorted_json_files(root: Path) -> list[Path]:
    return sorted(
        [path for path in root.rglob("*.json") if path.is_file()],
        key=lambda path: (_scope_sort_key(path.parent.name), path.parent.name, path.name),
    )


def _load_json(path: Path) -> Any:
    return json.loads(path.read_text(encoding="utf-8"))


def _normalize_input(entry: dict[str, Any]) -> dict[str, Any]:
    normalized = {"source": entry.get("source", "")}
    if entry.get("minus") is not None:
        normalized["minus"] = entry["minus"]
    return normalized


def _normalize_conditional(value: Any) -> Any:
    if value is None:
        return None
    if isinstance(value, dict) and "and" in value:
        return {"and": [_normalize_conditional(entry) for entry in value["and"]]}
    if isinstance(value, dict) and "or" in value:
        return {"or": [_normalize_conditional(entry) for entry in value["or"]]}
    if isinstance(value, dict):
        return {
            "indicator": value.get("indicator", ""),
            "operator": value.get("operator", ""),
            "value": value.get("value", ""),
        }
    return value


def _normalize_until(value: Any) -> Any:
    if not value:
        return None
    normalized = {"conditionType": value.get("conditionType", "")}
    if value.get("indicator") is not None:
        normalized["indicator"] = value.get("indicator", "")
    if value.get("minus") is not None:
        normalized["minus"] = value["minus"]
    return normalized


def _normalize_dependency(entry: dict[str, Any]) -> dict[str, Any]:
    normalized = {
        "name": entry.get("name", ""),
        "type": entry.get("type", ""),
    }
    if entry.get("size") is not None:
        normalized["size"] = entry["size"]
    if entry.get("referenceType") is not None:
        normalized["referenceType"] = entry["referenceType"]
    if entry.get("scope") is not None:
        normalized["scope"] = entry["scope"]
    return normalized


def _normalize_enum(entry: dict[str, Any]) -> dict[str, Any]:
    return {
        "name": entry.get("name", ""),
        "reference": entry.get("reference", ""),
        "notes": entry.get("notes", ""),
        "size": entry.get("size"),
        "endianness": entry.get("endianness"),
        "referenceCount": entry.get("referenceCount", 0),
        "fields": [
            {
                "name": field.get("name", ""),
                "loggingValue": field.get("loggingValue", ""),
                "value": field.get("value", ""),
                "notes": field.get("notes", ""),
            }
            for field in sorted(entry.get("fields", []), key=lambda item: item.get("name", ""))
        ],
    }


def _normalize_bitfield(entry: dict[str, Any]) -> dict[str, Any]:
    return {
        "name": entry.get("name", ""),
        "reference": entry.get("reference", ""),
        "notes": entry.get("notes", ""),
        "size": entry.get("size"),
        "endianness": entry.get("endianness"),
        "referenceCount": entry.get("referenceCount", 0),
        "fields": [
            {
                "name": field.get("name", ""),
                "description": field.get("description", ""),
                "notes": field.get("notes", ""),
                "type": field.get("type", ""),
                "referenceType": field.get("referenceType"),
                "bits": field.get("bits", ""),
            }
            for field in sorted(entry.get("fields", []), key=lambda item: item.get("bits", ""), reverse=True)
        ],
    }


def _normalize_object(entry: dict[str, Any]) -> dict[str, Any]:
    return {
        "name": entry.get("name", ""),
        "scope": entry.get("scope"),
        "reference": entry.get("reference", ""),
        "notes": entry.get("notes", ""),
        "logIndependently": entry.get("logIndependently", False),
        "logWithParent": entry.get("logWithParent", False),
        "referenceCount": entry.get("referenceCount", 0),
        "dependsOn": [
            _normalize_dependency(item)
            for item in sorted(entry.get("dependsOn", []), key=lambda item: item.get("name", ""))
        ],
        "fields": [
            {
                "name": field.get("name", ""),
                "description": field.get("description", ""),
                "notes": field.get("notes", ""),
                "type": field.get("type", ""),
                "referenceType": field.get("referenceType"),
                "scope": field.get("scope"),
                "size": field.get("size"),
                "endianness": field.get("endianness"),
                "elementType": field.get("elementType"),
                "input": _normalize_input(field["input"]) if field.get("input") else None,
                "inputs": [_normalize_input(item) for item in field.get("inputs", [])],
                "additionalInputs": [
                    _normalize_input(item)
                    for item in field.get("additionalInputs", [])
                ],
                "conditional": _normalize_conditional(field.get("conditional")),
                "until": _normalize_until(field.get("until")),
            }
            for field in sorted(entry.get("fields", []), key=lambda item: item.get("name", ""))
        ],
    }


def _normalize_switch(entry: dict[str, Any]) -> dict[str, Any]:
    return {
        "name": entry.get("name", ""),
        "scope": entry.get("scope"),
        "referenceCount": entry.get("referenceCount", 0),
        "dependsOn": _normalize_dependency(entry["dependsOn"]) if entry.get("dependsOn") else None,
        "additionalDependsOn": [
            _normalize_dependency(item)
            for item in sorted(entry.get("additionalDependsOn", []), key=lambda item: item.get("name", ""))
        ],
        "options": [
            {
                "value": option.get("value", ""),
                "action": {
                    "name": option.get("action", {}).get("name", ""),
                    "type": option.get("action", {}).get("type", ""),
                    "referenceType": option.get("action", {}).get("referenceType"),
                    "scope": option.get("action", {}).get("scope"),
                    "size": option.get("action", {}).get("size"),
                    "elementType": option.get("action", {}).get("elementType"),
                    "inputs": [
                        _normalize_input(item)
                        for item in option.get("action", {}).get("inputs", [])
                    ],
                    "until": _normalize_until(option.get("action", {}).get("until")),
                },
            }
            for option in sorted(entry.get("options", []), key=lambda item: item.get("value", ""))
        ],
        "default": (
            {
                "name": entry.get("default", {}).get("name", ""),
                "type": entry.get("default", {}).get("type", ""),
                "referenceType": entry.get("default", {}).get("referenceType"),
                "scope": entry.get("default", {}).get("scope"),
                "size": entry.get("default", {}).get("size"),
                "elementType": entry.get("default", {}).get("elementType"),
                "inputs": [
                    _normalize_input(item)
                    for item in entry.get("default", {}).get("inputs", [])
                ],
                "until": _normalize_until(entry.get("default", {}).get("until")),
            }
            if entry.get("default")
            else None
        ),
    }


def _normalize_file(path: Path, payload: Any) -> Any:
    if path.name == "config.json":
        normalized = dict(payload)
        normalized["Scopes"] = sorted(payload.get("Scopes", []), key=_scope_sort_key)
        normalized["Ports"] = sorted(
            payload.get("Ports", []),
            key=lambda item: (item.get("protocol", ""), item.get("port", 0)),
        )
        normalized["CustomFieldTypes"] = sorted(
            payload.get("CustomFieldTypes", []),
            key=lambda item: item.get("name", ""),
        )
        return normalized

    if path.name == "enums.json":
        return sorted((_normalize_enum(entry) for entry in payload), key=lambda item: item["name"])
    if path.name == "bitfields.json":
        return sorted((_normalize_bitfield(entry) for entry in payload), key=lambda item: item["name"])
    if path.name == "objects.json":
        return sorted((_normalize_object(entry) for entry in payload), key=lambda item: item["name"])
    if path.name == "switches.json":
        return sorted((_normalize_switch(entry) for entry in payload), key=lambda item: item["name"])
    return payload


def _diff(actual: Any, expected: Any, path: str = "") -> list[str]:
    diffs: list[str] = []
    if type(actual) != type(expected):
        diffs.append(f"{path or '<root>'}: type {type(actual).__name__} != {type(expected).__name__}")
        return diffs
    if isinstance(actual, dict):
        keys = sorted(set(actual) | set(expected))
        for key in keys:
            next_path = f"{path}.{key}" if path else key
            if key not in actual:
                diffs.append(f"{next_path}: missing in actual")
                continue
            if key not in expected:
                diffs.append(f"{next_path}: unexpected in actual")
                continue
            diffs.extend(_diff(actual[key], expected[key], next_path))
        return diffs
    if isinstance(actual, list):
        if len(actual) != len(expected):
            diffs.append(f"{path or '<root>'}: list length {len(actual)} != {len(expected)}")
            return diffs
        for index, (left, right) in enumerate(zip(actual, expected)):
            diffs.extend(_diff(left, right, f"{path}[{index}]"))
        return diffs
    if actual != expected:
        diffs.append(f"{path or '<root>'}: {actual!r} != {expected!r}")
    return diffs


def compare_dirs(actual_root: Path, expected_root: Path) -> list[str]:
    actual_files = {path.relative_to(actual_root).as_posix(): path for path in _sorted_json_files(actual_root)}
    expected_files = {path.relative_to(expected_root).as_posix(): path for path in _sorted_json_files(expected_root)}

    diffs: list[str] = []
    all_keys = sorted(set(actual_files) | set(expected_files))
    for key in all_keys:
        if key not in actual_files:
            diffs.append(f"{key}: missing in actual output")
            continue
        if key not in expected_files:
            diffs.append(f"{key}: unexpected file in actual output")
            continue

        actual_payload = _normalize_file(actual_files[key], _load_json(actual_files[key]))
        expected_payload = _normalize_file(expected_files[key], _load_json(expected_files[key]))
        file_diffs = _diff(actual_payload, expected_payload, key)
        diffs.extend(file_diffs[:25])
        if len(file_diffs) > 25:
            diffs.append(f"{key}: ... {len(file_diffs) - 25} additional differences omitted")
    return diffs


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Compare emitted IL against a baseline directory.")
    parser.add_argument("actual_root", type=Path, help="Generated IL root")
    parser.add_argument("expected_root", type=Path, help="Baseline IL root")
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    diffs = compare_dirs(args.actual_root, args.expected_root)
    if diffs:
        print("IL semantic diff failed:")
        for diff in diffs:
            print(f"- {diff}")
        return 1

    print("IL semantic diff passed.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
