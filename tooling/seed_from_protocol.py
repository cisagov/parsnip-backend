#!/usr/bin/env python3
"""
Seed the parsnip-backend database from a simple_protocol directory.

Reads config.json, enums.json, bitfields.json, and objects.json from the
protocol directory structure and POSTs all resources to the backend API.

Usage:
    python tooling/seed_from_protocol.py
    python tooling/seed_from_protocol.py --base-url http://localhost:5000
    python tooling/seed_from_protocol.py --protocol-dir /path/to/simple_protocol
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
    arg_parser.add_argument(
        "--parser-name",
        default=None,
        help="Override the parser name (defaults to config.json Protocol). Use when seeding a duplicate for parity comparisons.",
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
    protocol_name = args.parser_name or config["Protocol"]
    scope_names = config.get("Scopes", ["general"])
    print(f"Protocol     : {protocol_name}")
    print(f"Scopes       : {scope_names}")
    print()

    def _load_if_present(path):
        return load_json(path) if os.path.isfile(path) else []

    scope_files = {}
    for scope_name in scope_names:
        scope_path = os.path.join(protocol_dir, scope_name)
        if not os.path.isdir(scope_path):
            print(f"WARNING: scope directory not found, skipping: {scope_path}", file=sys.stderr)
            continue
        scope_files[scope_name] = {
            "enums":     _load_if_present(os.path.join(scope_path, "enums.json")),
            "bitfields": _load_if_present(os.path.join(scope_path, "bitfields.json")),
            "objects":   _load_if_present(os.path.join(scope_path, "objects.json")),
            "switches":  _load_if_present(os.path.join(scope_path, "switches.json")),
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
    config_payload = {
        "entry_point":       config["EntryPoint"],
        "uses_tcp":          config.get("usesTCP", False),
        "uses_udp":          config.get("usesUDP", False),
        "uses_layer_2":      config.get("usesLayer2", False),
        "version":           config.get("ParsnipVersion", "1.0"),
        "short_description": config.get("protocolShortDescription"),
        "long_description":  config.get("protocolLongDescription"),
        "port_tuple_ids":    port_tuple_ids,
    }
    if config.get("conversionFile"):
        config_payload["conversion_file"] = config["conversionFile"]
    if config.get("signatureFile"):
        config_payload["signature_file"] = config["signatureFile"]
    config_resp = api_post(base_url, "/configurations", config_payload)
    configuration_id = config_resp["configuration_id"]
    print(f"id={configuration_id}")

    # -----------------------------------------------------------------------
    # Step 2.5 — CustomFieldTypes (UserType records on the configuration)
    # -----------------------------------------------------------------------
    for user_type in config.get("CustomFieldTypes", []):
        print(f"Creating user_type '{user_type.get('name')}' ...", end=" ")
        ut_resp = api_post(base_url, f"/configurations/{configuration_id}/user_types", {
            "type_name":     user_type.get("name"),
            "function_name": user_type.get("interpretingFunction"),
            "return_type":   user_type.get("returnType"),
        })
        print(f"id={ut_resp['user_type_id']}")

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
                    until_payload = {
                        "condition_type": until_data["conditionType"],
                        "indicator":      until_data["indicator"],
                    }
                    if until_data.get("minus") is not None:
                        until_payload["minus"] = until_data["minus"]
                    until_resp = api_post(base_url, "/until_conditionals", until_payload)
                    of_payload["until_conditional_ids"] = [until_resp["until_conditional_id"]]

                # --- inputs ---
                # The IL uses `input` (singular) for switch-driven fields with
                # exactly one input, and `inputs` (plural) otherwise.
                # `additionalInputs` is a separate list flagged is_additional=True.
                input_ids = []
                singular_input = field_def.get("input")
                if singular_input:
                    inp_payload = {
                        "source":        singular_input["source"],
                        "is_additional": False,
                    }
                    if singular_input.get("minus") is not None:
                        inp_payload["minus"] = singular_input["minus"]
                    inp_resp = api_post(base_url, "/inputs", inp_payload)
                    input_ids.append(inp_resp["input_id"])

                for inp in field_def.get("inputs", []):
                    inp_payload = {
                        "source":        inp["source"],
                        "is_additional": False,
                    }
                    if inp.get("minus") is not None:
                        inp_payload["minus"] = inp["minus"]
                    inp_resp = api_post(base_url, "/inputs", inp_payload)
                    input_ids.append(inp_resp["input_id"])

                for inp in field_def.get("additionalInputs", []):
                    inp_payload = {
                        "source":        inp["source"],
                        "is_additional": True,
                    }
                    if inp.get("minus") is not None:
                        inp_payload["minus"] = inp["minus"]
                    inp_resp = api_post(base_url, "/inputs", inp_payload)
                    input_ids.append(inp_resp["input_id"])

                if input_ids:
                    of_payload["input_ids"] = input_ids

                # --- conditional (per-field predicate on indicator/operator/value) ---
                conditional_data = field_def.get("conditional")
                if conditional_data:
                    if isinstance(conditional_data, dict) and "or" in conditional_data:
                        tuples = conditional_data["or"]
                        cond_and, cond_or = False, True
                    elif isinstance(conditional_data, dict) and "and" in conditional_data:
                        tuples = conditional_data["and"]
                        cond_and, cond_or = True, False
                    else:
                        tuples = [conditional_data]
                        cond_and, cond_or = False, False

                    tuple_ids = []
                    for tup in tuples:
                        value = tup.get("value")
                        tup_resp = api_post(base_url, "/conditional_tuples", {
                            "indicator": tup.get("indicator", ""),
                            "operator":  tup.get("operator", ""),
                            "value":     str(value) if value is not None else "",
                        })
                        tuple_ids.append(tup_resp["conditional_tuple_id"])

                    cond_resp = api_post(base_url, "/conditional_fields", {
                        "conditional_and":      cond_and,
                        "conditional_or":       cond_or,
                        "conditional_tuple_ids": tuple_ids,
                    })
                    of_payload["conditional_field_ids"] = [cond_resp["conditional_field_id"]]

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
    # Step 8 — Switches
    # -----------------------------------------------------------------------
    def _create_switch_action(action_def):
        """Create a SwitchAction from an IL action dict; returns its id."""
        action_type = map_object_field_type(action_def.get("type"))
        element_type = action_def.get("elementType")
        action_payload = {
            "switch_action_name":           action_def.get("name"),
            "switch_action_type":           action_type,
            "switch_action_reference_type": action_def.get("referenceType"),
            "switch_action_scope":          action_def.get("scope"),
        }
        if element_type is not None:
            action_payload["switch_action_element_type"] = map_object_field_type(element_type)
        if action_def.get("size") is not None:
            action_payload["switch_action_size"] = action_def["size"]

        until = action_def.get("until")
        if until:
            action_payload["switch_action_until_condition_type"] = until.get("conditionType")
            if until.get("indicator") is not None:
                action_payload["switch_action_until_indicator"] = until["indicator"]
            if until.get("minus") is not None:
                action_payload["switch_action_until_minus"] = until["minus"]

        action_resp = api_post(base_url, "/switch_actions", action_payload)
        action_id = action_resp["switch_action_id"]

        # Inputs live on the action, posted one-at-a-time to the scoped endpoint.
        for inp in action_def.get("inputs", []):
            inp_payload = {
                "source":        inp["source"],
                "is_additional": False,
            }
            if inp.get("minus") is not None:
                inp_payload["minus"] = inp["minus"]
            api_post(base_url, f"/switch_actions/{action_id}/inputs", inp_payload)

        return action_id

    switch_id_map = {}
    for scope_name, files in scope_files.items():
        scope_id = scope_id_map.get(scope_name, default_scope_id)
        for sw_def in files.get("switches", []):
            sw_name = sw_def["name"]
            print(f"Creating switch '{sw_name}' ...", end=" ")

            # Options and actions
            option_ids = []
            for opt_def in sw_def.get("options", []):
                action_id = None
                if opt_def.get("action"):
                    action_id = _create_switch_action(opt_def["action"])
                opt_resp = api_post(base_url, "/switch_options", {
                    "switch_option_value": opt_def.get("value"),
                    "action_id":           action_id,
                })
                option_ids.append(opt_resp["switch_option_id"])

            default_action_id = None
            if sw_def.get("default"):
                default_action_id = _create_switch_action(sw_def["default"])

            # Create the switch itself
            sw_payload = {
                "switch_name":       sw_name,
                "switch_option_ids": option_ids,
                "scope_id":          scope_id,
            }
            if default_action_id is not None:
                sw_payload["default_action_id"] = default_action_id
            sw_resp = api_post(base_url, f"/parsers/{parser_id}/switches", sw_payload)
            switch_id = sw_resp["switch_id"]
            switch_id_map[sw_name] = switch_id

            # Primary + additional dependencies
            def _post_dep(dep_def):
                return api_post(base_url, "/dependencies", {
                    "name":           dep_def.get("name"),
                    "type":           dep_def.get("type"),
                    "size":           dep_def.get("size"),
                    "reference_type": dep_def.get("referenceType"),
                    "scope":          dep_def.get("scope"),
                })

            primary_dep = sw_def.get("dependsOn")
            if primary_dep:
                dep_resp = _post_dep(primary_dep)
                api_put(base_url, f"/switches/{switch_id}/dependencies", {
                    "dependency_id": dep_resp["dependency_id"],
                })
            for dep_def in sw_def.get("additionalDependsOn", []):
                dep_resp = _post_dep(dep_def)
                api_put(base_url, f"/switches/{switch_id}/dependencies", {
                    "dependency_id": dep_resp["dependency_id"],
                })

            print(f"id={switch_id} ({len(option_ids)} options)")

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
    print(f"  switches        : {len(switch_id_map)}  {list(switch_id_map)}")


if __name__ == "__main__":
    main()
