"""Integration tests for IL export preflight invariants.

Each test drives a minimal parser shape through the HTTP API, then calls
GET /parsers/{id}/generate_il and asserts the preflight rejects with a 422 +
structured diagnostic of the expected ``kind``. The happy path is covered by
``test_generate_il_endpoint.py``; this file targets the negative cases so a
regression in il_preflight.py surfaces here rather than shipping partial IL.
"""
import requests

from ..utils import BASE_URL, generate_unique_name


def _create_parser():
    parser_name = generate_unique_name("PreflightParser")
    response = requests.post(f"{BASE_URL}/parsers", json={"parser_name": parser_name})
    assert response.status_code == 201
    return response.json()["parser_id"], parser_name


def _create_config(parser_id, entry_point):
    response = requests.post(
        f"{BASE_URL}/parsers/{parser_id}/configuration",
        json={
            "entry_point": entry_point,
            "uses_tcp": True,
            "uses_udp": False,
            "uses_layer_2": False,
            "version": "1.0",
        },
    )
    assert response.status_code == 201
    return response.json()["configuration_id"]


def _cleanup(parser_id, configuration_id=None):
    requests.delete(f"{BASE_URL}/parsers/{parser_id}")
    if configuration_id is not None:
        requests.delete(f"{BASE_URL}/configurations/{configuration_id}")


def _kinds(response):
    return [d["kind"] for d in response.json().get("diagnostics", [])]


class TestIlPreflight:
    # ``missing_configuration`` is short-circuited to 404 at the endpoint
    # before preflight runs, so it isn't reachable through generate_il.

    def test_entry_point_missing(self):
        parser_id, _ = _create_parser()
        config_id = _create_config(parser_id, entry_point="")
        try:
            response = requests.get(f"{BASE_URL}/parsers/{parser_id}/generate_il")
            assert response.status_code == 422
            assert "entry_point_missing" in _kinds(response)
        finally:
            _cleanup(parser_id, config_id)

    def test_entry_point_not_found_qualified(self):
        parser_id, _ = _create_parser()
        config_id = _create_config(parser_id, entry_point="general.NoSuchObject")
        try:
            response = requests.get(f"{BASE_URL}/parsers/{parser_id}/generate_il")
            assert response.status_code == 422
            assert "entry_point_not_found" in _kinds(response)
        finally:
            _cleanup(parser_id, config_id)

    def test_entry_point_not_found_bare(self):
        parser_id, _ = _create_parser()
        config_id = _create_config(parser_id, entry_point="NoSuchObject")
        try:
            response = requests.get(f"{BASE_URL}/parsers/{parser_id}/generate_il")
            assert response.status_code == 422
            assert "entry_point_not_found" in _kinds(response)
        finally:
            _cleanup(parser_id, config_id)

    # ``entry_point_ambiguous`` requires two objects with the same name in
    # different scopes but the same parser. The Object model's
    # UniqueConstraint('parser_id', 'name') rejects that configuration at
    # write time, so the diagnostic is defensive-only. Skipping rather than
    # bypassing the DB constraint directly from a black-box integration test.

    def test_entry_point_parameterized(self):
        parser_id, _ = _create_parser()
        config_id = _create_config(parser_id, entry_point="general.Envelope")

        obj_response = requests.post(
            f"{BASE_URL}/parsers/{parser_id}/objects",
            json={
                "object_name": "Envelope",
                "object_reference": "",
                "object_note": "",
                "log_independently": False,
                "log_with_parent": True,
            },
        )
        assert obj_response.status_code == 201
        object_id = obj_response.json()["object_id"]

        dep_response = requests.post(
            f"{BASE_URL}/dependencies",
            json={
                "name": "length",
                "type": "uint",
                "size": 16,
                "reference_type": "uint",
                "scope": "general",
                "endianness": "big",
            },
        )
        assert dep_response.status_code == 201
        dependency_id = dep_response.json()["dependency_id"]

        assoc = requests.put(
            f"{BASE_URL}/objects/{object_id}/dependencies",
            json={"dependency_id": dependency_id},
        )
        assert assoc.status_code == 204

        try:
            response = requests.get(f"{BASE_URL}/parsers/{parser_id}/generate_il")
            assert response.status_code == 422
            kinds = _kinds(response)
            assert "entry_point_parameterized" in kinds
            parameterized = next(
                d for d in response.json()["diagnostics"] if d["kind"] == "entry_point_parameterized"
            )
            assert parameterized["object"] == "Envelope"
            assert parameterized["dependencies"] == ["length"]
        finally:
            _cleanup(parser_id, config_id)

    def test_object_field_reference_not_found(self):
        parser_id, _ = _create_parser()
        config_id = _create_config(parser_id, entry_point="general.Body")

        obj_response = requests.post(
            f"{BASE_URL}/parsers/{parser_id}/objects",
            json={
                "object_name": "Body",
                "object_reference": "",
                "object_note": "",
                "log_independently": False,
                "log_with_parent": True,
            },
        )
        assert obj_response.status_code == 201
        object_id = obj_response.json()["object_id"]

        # enum-typed field pointing to an enum that doesn't exist in any scope.
        field_response = requests.post(
            f"{BASE_URL}/objects/{object_id}/object_fields",
            json={
                "object_field_offset": 0,
                "object_field_name": "kind",
                "object_field_type": "enum",
                "object_field_reference_type": "NonexistentEnum",
            },
        )
        assert field_response.status_code == 201

        try:
            response = requests.get(f"{BASE_URL}/parsers/{parser_id}/generate_il")
            assert response.status_code == 422
            assert "object_field_reference_not_found" in _kinds(response)
        finally:
            _cleanup(parser_id, config_id)

    def test_field_undeclared_type(self):
        parser_id, _ = _create_parser()
        config_id = _create_config(parser_id, entry_point="general.Body")

        obj_response = requests.post(
            f"{BASE_URL}/parsers/{parser_id}/objects",
            json={
                "object_name": "Body",
                "object_reference": "",
                "object_note": "",
                "log_independently": False,
                "log_with_parent": True,
            },
        )
        assert obj_response.status_code == 201
        object_id = obj_response.json()["object_id"]

        # A custom type name that was never declared in configuration.user_types.
        field_response = requests.post(
            f"{BASE_URL}/objects/{object_id}/object_fields",
            json={
                "object_field_offset": 0,
                "object_field_name": "payload",
                "object_field_type": "UndeclaredCustomType",
            },
        )
        assert field_response.status_code == 201

        try:
            response = requests.get(f"{BASE_URL}/parsers/{parser_id}/generate_il")
            assert response.status_code == 422
            assert "field_undeclared_type" in _kinds(response)
        finally:
            _cleanup(parser_id, config_id)

    def test_object_field_offset_gap(self):
        parser_id, _ = _create_parser()
        config_id = _create_config(parser_id, entry_point="general.Body")

        obj_response = requests.post(
            f"{BASE_URL}/parsers/{parser_id}/objects",
            json={
                "object_name": "Body",
                "object_reference": "",
                "object_note": "",
                "log_independently": False,
                "log_with_parent": True,
            },
        )
        assert obj_response.status_code == 201
        object_id = obj_response.json()["object_id"]

        field_a = requests.post(
            f"{BASE_URL}/objects/{object_id}/object_fields",
            json={
                "object_field_offset": 0,
                "object_field_name": "first",
                "object_field_type": "uint",
                "object_field_size": 8,
            },
        )
        assert field_a.status_code == 201

        field_b = requests.post(
            f"{BASE_URL}/objects/{object_id}/object_fields",
            json={
                "object_field_offset": 2,
                "object_field_name": "third",
                "object_field_type": "uint",
                "object_field_size": 8,
            },
        )
        assert field_b.status_code == 201

        try:
            response = requests.get(f"{BASE_URL}/parsers/{parser_id}/generate_il")
            assert response.status_code == 422
            kinds = _kinds(response)
            assert "object_field_offset_gap" in kinds
            diagnostic = next(
                d
                for d in response.json()["diagnostics"]
                if d["kind"] == "object_field_offset_gap"
            )
            assert diagnostic["object"] == "Body"
            assert diagnostic["missing_offsets"] == [1]
            assert diagnostic["previous_offset"] == 0
            assert diagnostic["next_offset"] == 2
        finally:
            _cleanup(parser_id, config_id)
    
    def test_object_field_sub_byte_enum_requires_bitfield(self):
        parser_id, _ = _create_parser()
        config_id = _create_config(parser_id, entry_point="general.Body")

        enum_response = requests.post(
            f"{BASE_URL}/parsers/{parser_id}/enums",
            json={
                "enum_name": "MessageType",
                "enum_reference": "message_type",
                "enum_notes": "",
                "enum_size": 4,
                "enum_endianness": "big",
            },
        )
        assert enum_response.status_code == 201

        obj_response = requests.post(
            f"{BASE_URL}/parsers/{parser_id}/objects",
            json={
                "object_name": "Body",
                "object_reference": "",
                "object_note": "",
                "log_independently": False,
                "log_with_parent": True,
            },
        )
        assert obj_response.status_code == 201
        object_id = obj_response.json()["object_id"]

        field_response = requests.post(
            f"{BASE_URL}/objects/{object_id}/object_fields",
            json={
                "object_field_offset": 0,
                "object_field_name": "messageType",
                "object_field_type": "enum",
                "object_field_reference_type": "MessageType",
                "object_field_reference_scope": "general",
            },
        )
        assert field_response.status_code == 201

        try:
            response = requests.get(f"{BASE_URL}/parsers/{parser_id}/generate_il")
            assert response.status_code == 422
            kinds = _kinds(response)
            assert "object_field_sub_byte_enum_requires_bitfield" in kinds
            diagnostic = next(
                d
                for d in response.json()["diagnostics"]
                if d["kind"] == "object_field_sub_byte_enum_requires_bitfield"
            )
            assert diagnostic["object"] == "Body"
            assert diagnostic["field"] == "messageType"
            assert diagnostic["enum"] == "MessageType"
            assert diagnostic["enum_size"] == 4
        finally:
            _cleanup(parser_id, config_id)

    def test_switch_action_sub_byte_enum_requires_bitfield(self):
        parser_id, _ = _create_parser()
        config_id = _create_config(parser_id, entry_point="general.Body")

        enum_response = requests.post(
            f"{BASE_URL}/parsers/{parser_id}/enums",
            json={
                "enum_name": "MessageType",
                "enum_reference": "message_type",
                "enum_notes": "",
                "enum_size": 4,
                "enum_endianness": "big",
            },
        )
        assert enum_response.status_code == 201

        obj_response = requests.post(
            f"{BASE_URL}/parsers/{parser_id}/objects",
            json={
                "object_name": "Body",
                "object_reference": "",
                "object_note": "",
                "log_independently": True,
                "log_with_parent": False,
            },
        )
        assert obj_response.status_code == 201

        action_response = requests.post(
            f"{BASE_URL}/switch_actions",
            json={
                "switch_action_name": "messageType",
                "switch_action_type": "enum",
                "switch_action_reference_type": "MessageType",
                "switch_action_scope": "general",
            },
        )
        assert action_response.status_code == 201
        action_id = action_response.json()["switch_action_id"]

        switch_response = requests.post(
            f"{BASE_URL}/parsers/{parser_id}/switches",
            json={
                "switch_name": "BodySwitch",
                "switch_option_ids": [],
                "default_action_id": action_id,
            },
        )
        assert switch_response.status_code == 201

        try:
            response = requests.get(f"{BASE_URL}/parsers/{parser_id}/generate_il")
            assert response.status_code == 422
            kinds = _kinds(response)
            assert "switch_action_sub_byte_enum_requires_bitfield" in kinds
            diagnostic = next(
                d
                for d in response.json()["diagnostics"]
                if d["kind"] == "switch_action_sub_byte_enum_requires_bitfield"
            )
            assert diagnostic["switch"] == "BodySwitch"
            assert diagnostic["action"] == "messageType"
            assert diagnostic["enum"] == "MessageType"
            assert diagnostic["enum_size"] == 4
        finally:
            _cleanup(parser_id, config_id)
