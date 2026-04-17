#!/usr/bin/env python3
"""
Seed the parsnip-backend database from a simple_protocol directory.

Reads config.json, enums.json, bitfields.json, and objects.json from the
protocol directory structure and POSTs all resources to the backend API.

Usage:
    python scripts/seed_from_protocol.py
    python scripts/seed_from_protocol.py --base-url http://localhost:5000
    python scripts/seed_from_protocol.py --protocol-dir /path/to/simple_protocol
"""

import argparse
import json
import os
import sys

try:
    import requests
except ImportError:
    print("ERROR: 'requests' package is required. Install it with: pip install requests", file=sys.stderr)
    sys.exit(1)


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def load_json(path):
    with open(path) as f:
        return json.load(f)


def api_post(base_url, path, payload):
    url = f"{base_url}{path}"
    resp = requests.post(url, json=payload)
    if not resp.ok:
        print(f"  ERROR {resp.status_code} POST {path}", file=sys.stderr)
        print(f"  Payload: {json.dumps(payload, indent=2)}", file=sys.stderr)
        print(f"  Response: {resp.text}", file=sys.stderr)
        sys.exit(1)
    return resp.json()


def api_get(base_url, path):
    url = f"{base_url}{path}"
    resp = requests.get(url)
    if not resp.ok:
        print(f"  ERROR {resp.status_code} GET {path}: {resp.text}", file=sys.stderr)
        sys.exit(1)
    return resp.json()


def api_put(base_url, path, payload):
    url = f"{base_url}{path}"
    resp = requests.put(url, json=payload)
    if not resp.ok:
        print(f"  ERROR {resp.status_code} PUT {path}", file=sys.stderr)
        print(f"  Payload: {json.dumps(payload, indent=2)}", file=sys.stderr)
        print(f"  Response: {resp.text}", file=sys.stderr)
        sys.exit(1)


def parse_bits(bits_str):
    """Parse '4..7' into (starting_bit=4, ending_bit=7). Single-bit '3' → (3, 3)."""
    if ".." in bits_str:
        lo, hi = bits_str.split("..", 1)
        return int(lo), int(hi)
    val = int(bits_str)
    return val, val


OBJECT_FIELD_TYPE_MAP = {
    "bits": "bitfield",
    "addr": "bytes",
}

COMPLEX_OBJECT_FIELD_TYPES = {"enum", "object", "bitfield", "switch"}


def map_object_field_type(field_type):
    """Map simple_protocol field types to API-valid field types."""
    return OBJECT_FIELD_TYPE_MAP.get(field_type, field_type)


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------

def main():
    arg_parser = argparse.ArgumentParser(
        description="Seed parsnip-backend from a simple_protocol directory."
    )
    arg_parser.add_argument(
        "--base-url",
        default="http://localhost:5000",
        help="Backend base URL (default: http://localhost:5000)",
    )
    arg_parser.add_argument(
        "--protocol-dir",
        default=os.path.join(
            os.path.dirname(os.path.abspath(__file__)), "..", "..", "simple_protocol"
        ),
        help="Path to protocol directory (default: ../../simple_protocol relative to this script)",
    )
    args = arg_parser.parse_args()

    base_url = args.base_url.rstrip("/")
    protocol_dir = os.path.abspath(args.protocol_dir)

    if not os.path.isdir(protocol_dir):
        print(f"ERROR: protocol directory not found: {protocol_dir}", file=sys.stderr)
        sys.exit(1)

    print(f"Protocol dir : {protocol_dir}")
    print(f"Backend URL  : {base_url}")
    print()

    # -----------------------------------------------------------------------
    # Load source files
    # config.json lives inside the general scope folder
    # -----------------------------------------------------------------------
    config = load_json(os.path.join(protocol_dir, "general", "config.json"))
    protocol_name = config["Protocol"]
    scope_names = config.get("Scopes", ["general"])
    print(f"Protocol     : {protocol_name}")
    print(f"Scopes       : {scope_names}")
    print()

    scope_files = {}
    for scope_name in scope_names:
        scope_path = os.path.join(protocol_dir, scope_name)
        if not os.path.isdir(scope_path):
            print(f"WARNING: scope directory not found, skipping: {scope_path}", file=sys.stderr)
            continue
        scope_files[scope_name] = {
            "enums":     load_json(os.path.join(scope_path, "enums.json")),
            "bitfields": load_json(os.path.join(scope_path, "bitfields.json")),
            "objects":   load_json(os.path.join(scope_path, "objects.json")),
        }

    # -----------------------------------------------------------------------
    # Step 1 — Port tuples
    # -----------------------------------------------------------------------
    port_tuple_ids = []
    for port in config.get("Ports", []):
        print(f"Creating port tuple {port['protocol']}:{port['port']} ...", end=" ")
        resp = api_post(base_url, "/port_tuples", {
            "tcp_or_udp": port["protocol"],
            "number":     port["port"],
        })
        port_tuple_ids.append(resp["port_tuple_id"])
        print(f"id={resp['port_tuple_id']}")

    # -----------------------------------------------------------------------
    # Step 2 — Configuration
    # -----------------------------------------------------------------------
    print("Creating configuration ...", end=" ")
    config_resp = api_post(base_url, "/configurations", {
        "entry_point":       config["EntryPoint"],
        "uses_tcp":          config.get("usesTCP", False),
        "uses_udp":          config.get("usesUDP", False),
        "uses_layer_2":      config.get("usesLayer2", False),
        "version":           config.get("ParsnipVersion", "1.0"),
        "short_description": config.get("protocolShortDescription"),
        "long_description":  config.get("protocolLongDescription"),
        "port_tuple_ids":    port_tuple_ids,
    })
    configuration_id = config_resp["configuration_id"]
    print(f"id={configuration_id}")

    # -----------------------------------------------------------------------
    # Step 3 — Parser
    # -----------------------------------------------------------------------
    print(f"Creating parser '{protocol_name}' ...", end=" ")
    parser_resp = api_post(base_url, "/parsers", {
        "parser_name":      protocol_name,
        "configuration_id": configuration_id,
    })
    parser_id = parser_resp["parser_id"]
    print(f"id={parser_id}")

    # -----------------------------------------------------------------------
    # Step 4 — Resolve scope IDs
    #   Creating the configuration auto-creates a "general" scope. Look it
    #   up and create any additional declared scopes that are missing.
    # -----------------------------------------------------------------------
    scopes_resp = api_get(base_url, f"/configurations/{configuration_id}/scopes")
    scope_id_map = {s["name"]: s["scope_id"] for s in scopes_resp["scopes"]}

    for scope_name in scope_names:
        if scope_name not in scope_id_map:
            print(f"Creating scope '{scope_name}' ...", end=" ")
            scope_resp = api_post(
                base_url,
                f"/configurations/{configuration_id}/scopes",
                {"name": scope_name},
            )
            scope_id_map[scope_name] = scope_resp["scope_id"]
            print(f"id={scope_resp['scope_id']}")

    default_scope_name = scope_names[0] if scope_names else "general"
    default_scope_id   = scope_id_map.get(default_scope_name)
    print(f"Scopes resolved: {scope_id_map}")
    print()

    # -----------------------------------------------------------------------
    # Step 5 — Enums
    # -----------------------------------------------------------------------
    enum_id_map = {}  # enum name -> enum_id
    for scope_name, files in scope_files.items():
        scope_id = scope_id_map.get(scope_name, default_scope_id)
        for enum_def in files["enums"]:
            enum_name = enum_def["name"]
            print(f"Creating enum '{enum_name}' ...", end=" ")

            # Create each enum value first
            enum_value_ids = []
            for field in enum_def.get("fields", []):
                ev_resp = api_post(base_url, "/enum_values", {
                    "enum_value_name": field["name"],
                    "enum_value":      str(field["value"]),
                    "enum_log_value":  field.get("loggingValue") or field["name"],
                    "enum_value_note": field.get("notes", "") or "",
                })
                enum_value_ids.append(ev_resp["enum_value_id"])

            enum_resp = api_post(base_url, f"/parsers/{parser_id}/enums", {
                "enum_name":       enum_name,
                "enum_reference":  enum_def.get("reference", "") or "",
                "enum_notes":      enum_def.get("notes", "") or "",
                "enum_size":       enum_def["size"],
                "enum_endianness": "big",
                "scope_id":        scope_id,
                "enum_value_ids":  enum_value_ids,
            })
            enum_id_map[enum_name] = enum_resp["enum_id"]
            print(f"id={enum_resp['enum_id']} ({len(enum_value_ids)} values)")

    # -----------------------------------------------------------------------
    # Step 6 — Bitfields
    # -----------------------------------------------------------------------
    bitfield_id_map = {}  # bitfield name -> bitfield_id
    for scope_name, files in scope_files.items():
        scope_id = scope_id_map.get(scope_name, default_scope_id)
        for bf_def in files["bitfields"]:
            bf_name = bf_def["name"]
            print(f"Creating bitfield '{bf_name}' ...", end=" ")

            # Create each bitfield field first
            bf_field_ids = []
            for field in bf_def.get("fields", []):
                bits_str = field.get("bits", "0")
                start_bit, end_bit = parse_bits(bits_str)

                ref_type = field.get("referenceType") or ""
                bf_field_resp = api_post(base_url, "/bitfield_fields", {
                    "field_name":        field["name"],
                    "field_description": field.get("description", "") or "",
                    "field_note":        field.get("notes", "") or "",
                    "field_type":        field["type"],
                    "reference_type":    ref_type,
                    "starting_bit":      start_bit,
                    "ending_bit":        end_bit,
                })
                bf_field_ids.append(bf_field_resp["bitfield_field_id"])

            bf_resp = api_post(base_url, f"/parsers/{parser_id}/bitfields", {
                "bitfield_name":       bf_name,
                "bitfield_size":       bf_def["size"],
                "bitfield_endianness": "big",
                "bitfield_note":       bf_def.get("notes", "") or "",
                "bitfield_reference":  bf_def.get("reference", "") or "",
                "scope_id":            scope_id,
                "bitfield_field_ids":  bf_field_ids,
            })
            bitfield_id_map[bf_name] = bf_resp["bitfield_id"]
            print(f"id={bf_resp['bitfield_id']} ({len(bf_field_ids)} fields)")

    # -----------------------------------------------------------------------
    # Step 7 — Objects
    # -----------------------------------------------------------------------
    object_id_map = {}  # object name -> object_id
    for scope_name, files in scope_files.items():
        scope_id = scope_id_map.get(scope_name, default_scope_id)
        for obj_def in files["objects"]:
            obj_name = obj_def["name"]
            print(f"Creating object '{obj_name}' ...", end=" ")

            # Build all object fields first, then create the parent object
            of_ids = []
            for offset, field_def in enumerate(obj_def.get("fields", [])):
                raw_type = field_def["type"]
                api_type = map_object_field_type(raw_type)

                # Determine reference_scope: use the field's explicit scope if
                # present, otherwise fall back to the current scope directory.
                ref_scope = field_def.get("scope") or None
                if not ref_scope and api_type in COMPLEX_OBJECT_FIELD_TYPES:
                    ref_scope = scope_name

                of_payload = {
                    "name":        field_def["name"],
                    "offset":      offset,
                    "type":        api_type,
                    "description": field_def.get("description", "") or "",
                    "notes":       field_def.get("notes", "") or "",
                }

                if field_def.get("size") is not None:
                    of_payload["size"] = field_def["size"]

                ref_type = field_def.get("referenceType")
                if ref_type:
                    of_payload["reference_type"] = ref_type

                if field_def.get("elementType"):
                    of_payload["element_type"] = field_def["elementType"]

                if ref_scope:
                    of_payload["reference_scope"] = ref_scope

                # --- until conditionals (e.g. list fields with COUNT/BYTES) ---
                until_data = field_def.get("until")
                if until_data:
                    until_resp = api_post(base_url, "/until_conditionals", {
                        "condition_type": until_data["conditionType"],
                        "indicator":      until_data["indicator"],
                    })
                    of_payload["until_conditional_ids"] = [until_resp["until_conditional_id"]]

                # --- inputs (e.g. length passed to a sub-object) ---
                inputs_data = field_def.get("inputs", [])
                if inputs_data:
                    input_ids = []
                    for inp in inputs_data:
                        inp_resp = api_post(base_url, "/inputs", {
                            "source":      inp["source"],
                            "is_additional": inp.get("isAdditional", False),
                        })
                        input_ids.append(inp_resp["input_id"])
                    of_payload["input_ids"] = input_ids

                of_resp = api_post(base_url, "/object_fields", of_payload)
                of_ids.append(of_resp["object_field_id"])

            # Create the object itself, associating all fields at once
            obj_resp = api_post(base_url, f"/parsers/{parser_id}/objects", {
                "name":             obj_name,
                "reference":        obj_def.get("reference", "") or "",
                "note":             obj_def.get("notes", "") or "",
                "log_independently": obj_def.get("logIndependently", False),
                "log_with_parent":  obj_def.get("logWithParent", False),
                "scope_id":         scope_id,
                "object_field_ids": of_ids,
            })
            obj_id = obj_resp["object_id"]
            object_id_map[obj_name] = obj_id
            print(f"id={obj_id} ({len(of_ids)} fields)")

            # Associate dependsOn entries with the newly created object
            for dep_def in obj_def.get("dependsOn", []):
                dep_resp = api_post(base_url, "/dependencies", {
                    "name": dep_def.get("name"),
                    "type": dep_def.get("type"),
                    "size": dep_def.get("size"),
                    "reference_type": dep_def.get("referenceType"),
                    "scope": dep_def.get("scope"),
                })
                api_put(base_url, f"/objects/{obj_id}/dependencies", {
                    "dependency_id": dep_resp["dependency_id"],
                })

    # -----------------------------------------------------------------------
    # Summary
    # -----------------------------------------------------------------------
    print()
    print("=" * 50)
    print(f"Done!  Parser '{protocol_name}' seeded successfully.")
    print(f"  parser_id       : {parser_id}")
    print(f"  configuration_id: {configuration_id}")
    print(f"  enums           : {len(enum_id_map)}  {list(enum_id_map)}")
    print(f"  bitfields       : {len(bitfield_id_map)}  {list(bitfield_id_map)}")
    print(f"  objects         : {len(object_id_map)}  {list(object_id_map)}")


if __name__ == "__main__":
    main()
