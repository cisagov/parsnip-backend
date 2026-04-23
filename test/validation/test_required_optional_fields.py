import requests

from ..utils import BASE_URL, TestData, generate_unique_name, get_general_scope_id_global


def test_dependency_type_and_size_validation():
    base = TestData.get_dependency_data()

    unknown_type = requests.post(
        f"{BASE_URL}/dependencies",
        json={**base, "name": generate_unique_name("DepBadType"), "type": "not-a-real-type"},
    )
    assert unknown_type.status_code == 400

    bad_uint_size = requests.post(
        f"{BASE_URL}/dependencies",
        json={**base, "name": generate_unique_name("DepBadUintSize"), "type": "uint", "size": 12},
    )
    assert bad_uint_size.status_code == 400

    bad_addr_size = requests.post(
        f"{BASE_URL}/dependencies",
        json={
            **base,
            "name": generate_unique_name("DepBadAddrSize"),
            "type": "addr",
            "size": 8,
            "reference_type": None,
        },
    )
    assert bad_addr_size.status_code == 400

    valid_addr = requests.post(
        f"{BASE_URL}/dependencies",
        json={
            **base,
            "name": generate_unique_name("DepAddr"),
            "type": "addr",
            "size": 32,
            "reference_type": None,
        },
    )
    assert valid_addr.status_code == 201
    requests.delete(f"{BASE_URL}/dependencies/{valid_addr.json()['dependency_id']}")


def test_parser_configuration_required_fields():
    parser_name = generate_unique_name("ReqCfgParser")
    create_parser = requests.post(f"{BASE_URL}/parsers", json={"parser_name": parser_name})
    assert create_parser.status_code == 201
    parser_id = create_parser.json()["parser_id"]

    missing_required = requests.post(
        f"{BASE_URL}/parsers/{parser_id}/configuration",
        json={
            "entry_point": "entry",
            "uses_tcp": True,
            "uses_layer_2": False,
            # uses_udp intentionally omitted
        },
    )
    assert missing_required.status_code == 400

    missing_version = requests.post(
        f"{BASE_URL}/parsers/{parser_id}/configuration",
        json={
            "entry_point": "entry",
            "uses_tcp": True,
            "uses_layer_2": False,
            "uses_udp": False,
        },
    )
    assert missing_version.status_code == 400

    valid_minimal = requests.post(
        f"{BASE_URL}/parsers/{parser_id}/configuration",
        json={
            "entry_point": "entry",
            "uses_tcp": True,
            "uses_layer_2": False,
            "uses_udp": False,
            "version": "1.0.0",
        },
    )
    assert valid_minimal.status_code == 201

    configuration_id = valid_minimal.json()["configuration_id"]
    requests.delete(f"{BASE_URL}/parsers/{parser_id}/configuration")
    requests.delete(f"{BASE_URL}/configurations/{configuration_id}")
    requests.delete(f"{BASE_URL}/parsers/{parser_id}")


def test_enum_required_and_optional_fields():
    enum_payload = TestData.get_enum_data()

    missing_required = requests.post(
        f"{BASE_URL}/enums",
        json={"enum_name": generate_unique_name("ReqEnum")},
    )
    assert missing_required.status_code == 400

    valid_full = requests.post(f"{BASE_URL}/enums", json=enum_payload)
    assert valid_full.status_code == 201
    enum_id = valid_full.json()["enum_id"]
    get_enum = requests.get(f"{BASE_URL}/enums/{enum_id}")
    assert get_enum.status_code == 200
    assert get_enum.json()["scope_id"] == enum_payload["scope_id"]
    requests.delete(f"{BASE_URL}/enums/{enum_id}")


def test_enum_value_required_and_optional_fields():
    enum_create = requests.post(f"{BASE_URL}/enums", json=TestData.get_enum_data())
    assert enum_create.status_code == 201
    enum_id = enum_create.json()["enum_id"]

    missing_required = requests.post(
        f"{BASE_URL}/enums/{enum_id}/enum_values",
        json={"enum_value": "1", "enum_log_value": "ONE"},
    )
    assert missing_required.status_code == 400

    valid_minimal = requests.post(
        f"{BASE_URL}/enums/{enum_id}/enum_values",
        json={
            "enum_value_name": generate_unique_name("EnumVal"),
            "enum_value": "1",
            "enum_log_value": "ONE",
            "enum_value_note": "Required enum value note",
        },
    )
    assert valid_minimal.status_code == 201
    value_id = valid_minimal.json()["enum_value_id"]

    requests.delete(f"{BASE_URL}/enum_values/{value_id}")
    requests.delete(f"{BASE_URL}/enums/{enum_id}")


def test_bitfield_required_and_optional_fields():
    missing_required = requests.post(
        f"{BASE_URL}/bitfields",
        json={"bitfield_name": generate_unique_name("ReqBitfield")},
    )
    assert missing_required.status_code == 400

    bitfield_payload = TestData.get_bitfield_data()
    valid_full = requests.post(f"{BASE_URL}/bitfields", json=bitfield_payload)
    assert valid_full.status_code == 201
    bitfield_id = valid_full.json()["bitfield_id"]
    get_bitfield = requests.get(f"{BASE_URL}/bitfields/{bitfield_id}")
    assert get_bitfield.status_code == 200
    assert get_bitfield.json()["scope_id"] == bitfield_payload["scope_id"]
    requests.delete(f"{BASE_URL}/bitfields/{bitfield_id}")


def test_parser_scoped_bitfield_requires_all_non_id_fields():
    general_scope_id = get_general_scope_id_global()
    parser_name = generate_unique_name("ReqScopedBitfieldParser")
    create_parser = requests.post(f"{BASE_URL}/parsers", json={"parser_name": parser_name})
    assert create_parser.status_code == 201
    parser_id = create_parser.json()["parser_id"]

    missing_required = requests.post(
        f"{BASE_URL}/parsers/{parser_id}/bitfields",
        json={"bitfield_name": generate_unique_name("ReqBitfield"), "bitfield_size": 32},
    )
    assert missing_required.status_code == 400

    valid_without_field_ids = requests.post(
        f"{BASE_URL}/parsers/{parser_id}/bitfields",
        json={
            "bitfield_name": generate_unique_name("ReqBitfield"),
            "bitfield_size": 32,
            "bitfield_endianness": "little",
            "bitfield_note": "Required note",
            "bitfield_reference": "Required reference",
            "scope_id": general_scope_id,
        },
    )
    assert valid_without_field_ids.status_code == 201
    bitfield_id = valid_without_field_ids.json()["bitfield_id"]
    get_bitfield = requests.get(f"{BASE_URL}/bitfields/{bitfield_id}")
    assert get_bitfield.status_code == 200
    assert get_bitfield.json()["scope_id"] == general_scope_id

    requests.delete(f"{BASE_URL}/bitfields/{bitfield_id}")
    requests.delete(f"{BASE_URL}/parsers/{parser_id}")


def test_bitfield_field_required_and_optional_fields():
    missing_required = requests.post(
        f"{BASE_URL}/bitfield_fields",
        json={"bitfield_field_name": generate_unique_name("ReqField")},
    )
    assert missing_required.status_code == 400

    valid_full = requests.post(
        f"{BASE_URL}/bitfield_fields",
        json={
            "bitfield_field_name": generate_unique_name("ReqField"),
            "bitfield_field_description": "Required description",
            "bitfield_field_note": "Required note",
            "bitfield_field_type": "enum",
            "bitfield_field_reference_type": "ExampleEnum",
            "bitfield_field_starting_bit": 0,
            "bitfield_field_ending_bit": 0,
        },
    )
    assert valid_full.status_code == 201
    field_id = valid_full.json()["bitfield_field_id"]
    requests.delete(f"{BASE_URL}/bitfield_fields/{field_id}")

    invalid_with_parent = requests.post(
        f"{BASE_URL}/bitfield_fields",
        json={
            "bitfield_field_name": generate_unique_name("ReqField"),
            "bitfield_field_type": "uint",
            "bitfield_field_starting_bit": 0,
            "bitfield_id": 1,
        },
    )
    assert invalid_with_parent.status_code == 400

    invalid_with_field_scope = requests.post(
        f"{BASE_URL}/bitfield_fields",
        json={
            "bitfield_field_name": generate_unique_name("ReqField"),
            "bitfield_field_type": "uint",
            "bitfield_field_starting_bit": 0,
            "field_scope": "global",
        },
    )
    assert invalid_with_field_scope.status_code == 400


def test_object_field_required_and_optional_fields():
    missing_required = requests.post(
        f"{BASE_URL}/object_fields",
        json={"object_field_name": generate_unique_name("ReqObjField")},
    )
    assert missing_required.status_code == 400

    valid_minimal = requests.post(
        f"{BASE_URL}/object_fields",
        json={
            "object_field_offset": 0,
            "object_field_name": generate_unique_name("ReqObjField"),
            "object_field_type": "uint",
        },
    )
    assert valid_minimal.status_code == 201
    field_id = valid_minimal.json()["object_field_id"]
    requests.delete(f"{BASE_URL}/object_fields/{field_id}")


def test_switch_required_and_optional_fields():
    general_scope_id = get_general_scope_id_global()

    missing_required = requests.post(
        f"{BASE_URL}/switches",
        json={"switch_name": generate_unique_name("ReqSwitch")},
    )
    assert missing_required.status_code == 400

    valid_minimal = requests.post(
        f"{BASE_URL}/switches",
        json={
            "switch_name": generate_unique_name("ReqSwitch"),
            "switch_option_ids": [],
            "scope_id": general_scope_id,
        },
    )
    assert valid_minimal.status_code == 201
    switch_id = valid_minimal.json()["switch_id"]
    get_switch = requests.get(f"{BASE_URL}/switches/{switch_id}")
    assert get_switch.status_code == 200
    assert get_switch.json()["scope_id"] == general_scope_id
    requests.delete(f"{BASE_URL}/switches/{switch_id}")


def test_switch_option_and_action_required_fields():
    missing_action = requests.post(
        f"{BASE_URL}/switch_options",
        json={"switch_option_value": generate_unique_name("ReqOption")},
    )
    assert missing_action.status_code == 400

    # Primitive action types (uint/int/bool/float/bytes/string) legitimately
    # have no scope — scope is only required for complex types (enum/object/
    # bitfield/switch) where it qualifies the reference lookup. A scope-less
    # primitive action should still be accepted.
    primitive_no_scope_action = requests.post(
        f"{BASE_URL}/switch_actions",
        json={
            "switch_action_name": generate_unique_name("ReqAction"),
            "switch_action_type": "uint",
            "switch_action_reference_type": "uint",
        },
    )
    assert primitive_no_scope_action.status_code == 201

    missing_type_action = requests.post(
        f"{BASE_URL}/switch_actions",
        json={
            "switch_action_name": generate_unique_name("ReqAction"),
        },
    )
    assert missing_type_action.status_code == 400

    action_create = requests.post(f"{BASE_URL}/switch_actions", json=TestData.get_switch_action_data())
    assert action_create.status_code == 201
    action_id = action_create.json()["switch_action_id"]

    valid_option = requests.post(
        f"{BASE_URL}/switch_options",
        json={
            "switch_option_value": generate_unique_name("ReqOption"),
            "action_id": action_id,
        },
    )
    assert valid_option.status_code == 201
    option_id = valid_option.json()["switch_option_id"]

    requests.delete(f"{BASE_URL}/switch_options/{option_id}")
    requests.delete(f"{BASE_URL}/switch_actions/{action_id}")


def test_switch_option_update_requires_action_id():
    action_create = requests.post(f"{BASE_URL}/switch_actions", json=TestData.get_switch_action_data())
    assert action_create.status_code == 201
    action_id = action_create.json()["switch_action_id"]

    second_action_create = requests.post(f"{BASE_URL}/switch_actions", json=TestData.get_switch_action_data())
    assert second_action_create.status_code == 201
    second_action_id = second_action_create.json()["switch_action_id"]

    option_create = requests.post(
        f"{BASE_URL}/switch_options",
        json={
            "switch_option_value": generate_unique_name("ReqOption"),
            "action_id": action_id,
        },
    )
    assert option_create.status_code == 201
    option_id = option_create.json()["switch_option_id"]

    missing_action = requests.put(
        f"{BASE_URL}/switch_options/{option_id}",
        json={"switch_option_value": generate_unique_name("UpdatedOption")},
    )
    assert missing_action.status_code == 400

    valid_update = requests.put(
        f"{BASE_URL}/switch_options/{option_id}",
        json={
            "switch_option_value": generate_unique_name("UpdatedOption"),
            "action_id": second_action_id,
        },
    )
    assert valid_update.status_code == 204

    requests.delete(f"{BASE_URL}/switch_options/{option_id}")
    requests.delete(f"{BASE_URL}/switch_actions/{action_id}")
    requests.delete(f"{BASE_URL}/switch_actions/{second_action_id}")


def test_dependency_required_and_optional_fields():
    missing_required = requests.post(
        f"{BASE_URL}/dependencies",
        json={"name": generate_unique_name("ReqDependency")},
    )
    assert missing_required.status_code == 400

    valid_minimal = requests.post(
        f"{BASE_URL}/dependencies",
        json={
            "name": generate_unique_name("ReqDependency"),
            "type": "uint",
        },
    )
    assert valid_minimal.status_code == 201
    dependency_id = valid_minimal.json()["dependency_id"]

    invalid_with_object = requests.post(
        f"{BASE_URL}/dependencies",
        json={
            "name": generate_unique_name("ReqDependency"),
            "type": "uint",
            "object_id": 1,
        },
    )
    assert invalid_with_object.status_code == 400

    invalid_with_switch = requests.put(
        f"{BASE_URL}/dependencies/{dependency_id}",
        json={
            "name": generate_unique_name("ReqDependency"),
            "switch_id": 1,
        },
    )
    assert invalid_with_switch.status_code == 400

    requests.delete(f"{BASE_URL}/dependencies/{dependency_id}")
