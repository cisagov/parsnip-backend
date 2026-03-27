import requests

from ..utils import BASE_URL, TestData, generate_unique_name


def _create_configuration_and_parser():
    parser_name = generate_unique_name("ImpactParser")
    create_parser = requests.post(f"{BASE_URL}/parsers", json={"parser_name": parser_name})
    assert create_parser.status_code == 201
    parser_id = create_parser.json()["parser_id"]

    config_data = TestData.get_configuration_data()
    create_config = requests.post(
        f"{BASE_URL}/parsers/{parser_id}/configuration",
        json=config_data,
    )
    assert create_config.status_code == 201
    config_id = create_config.json()["configuration_id"]
    return config_id, parser_name, parser_id


def _create_parser():
    parser_name = generate_unique_name("ImpactParser")
    create_parser = requests.post(f"{BASE_URL}/parsers", json={"parser_name": parser_name})
    assert create_parser.status_code == 201
    return parser_name, create_parser.json()["parser_id"]


def test_delete_impacted_parsers_for_configuration_resources():
    config_id, parser_name, parser_id = _create_configuration_and_parser()

    # Port tuple
    create_pt = requests.post(
        f"{BASE_URL}/port_tuples",
        json={"number": 443, "tcp_or_udp": "tcp"},
    )
    assert create_pt.status_code == 201
    port_tuple_id = create_pt.json()["port_tuple_id"]

    associate_pt = requests.put(
        f"{BASE_URL}/configurations/{config_id}/port_tuples",
        json={"port_tuple_id": port_tuple_id},
    )
    assert associate_pt.status_code == 204

    delete_pt = requests.delete(f"{BASE_URL}/port_tuples/{port_tuple_id}")
    assert delete_pt.status_code == 200
    assert delete_pt.json()["impacted_parser_names"] == [parser_name]

    # Scope
    create_scope = requests.post(
        f"{BASE_URL}/scopes",
        json={"name": generate_unique_name("ImpactScope")},
    )
    assert create_scope.status_code == 201
    scope_id = create_scope.json()["scope_id"]

    associate_scope = requests.put(
        f"{BASE_URL}/configurations/{config_id}/scopes",
        json={"scope_id": scope_id},
    )
    assert associate_scope.status_code == 204

    delete_scope = requests.delete(f"{BASE_URL}/scopes/{scope_id}")
    assert delete_scope.status_code == 200
    assert delete_scope.json()["impacted_parser_names"] == [parser_name]

    # User type
    create_ut = requests.post(
        f"{BASE_URL}/user_types",
        json={
            "type_name": generate_unique_name("ImpactType"),
            "function_name": "parse_impact",
            "return_type": "uint",
        },
    )
    assert create_ut.status_code == 201
    user_type_id = create_ut.json()["user_type_id"]

    associate_ut = requests.put(
        f"{BASE_URL}/configurations/{config_id}/user_types",
        json={"user_type_id": user_type_id},
    )
    assert associate_ut.status_code == 204

    delete_ut = requests.delete(f"{BASE_URL}/user_types/{user_type_id}")
    assert delete_ut.status_code == 200
    assert delete_ut.json()["impacted_parser_names"] == [parser_name]

    # Copyright
    create_cp = requests.post(
        f"{BASE_URL}/copyright_entries",
        json={
            "copyright_holder_name": "Impact Org",
            "copyright_contact_email": "impact@example.com",
            "license": "MIT",
        },
    )
    assert create_cp.status_code == 201
    copyright_id = create_cp.json()["copyright_id"]

    associate_cp = requests.put(
        f"{BASE_URL}/configurations/{config_id}/copyright_entries",
        json={"copyright_id": copyright_id},
    )
    assert associate_cp.status_code == 204

    delete_cp = requests.delete(f"{BASE_URL}/copyright_entries/{copyright_id}")
    assert delete_cp.status_code == 200
    assert delete_cp.json()["impacted_parser_names"] == [parser_name]
    assert delete_cp.json()["impacted_configurations"] == [config_id]

    # cleanup
    delete_config = requests.delete(f"{BASE_URL}/parsers/{parser_id}/configuration")
    assert delete_config.status_code == 204
    delete_configuration = requests.delete(f"{BASE_URL}/configurations/{config_id}")
    assert delete_configuration.status_code == 200
    delete_parser = requests.delete(f"{BASE_URL}/parsers/{parser_id}")
    assert delete_parser.status_code == 204


def test_delete_impacted_parsers_for_enums():
    parser_name = generate_unique_name("ImpactParser")
    create_parser = requests.post(f"{BASE_URL}/parsers", json={"parser_name": parser_name})
    assert create_parser.status_code == 201
    parser_id = create_parser.json()["parser_id"]

    enum_data = TestData.get_enum_data()
    create_enum = requests.post(f"{BASE_URL}/parsers/{parser_id}/enums", json=enum_data)
    assert create_enum.status_code == 201
    enum_id = create_enum.json()["enum_id"]

    delete_enum = requests.delete(f"{BASE_URL}/enums/{enum_id}")
    assert delete_enum.status_code == 200
    assert delete_enum.json()["impacted_parser_names"] == [parser_name]

    delete_parser = requests.delete(f"{BASE_URL}/parsers/{parser_id}")
    assert delete_parser.status_code == 204


def test_delete_impacted_enums_for_enumvalues():
    enum_data = TestData.get_enum_data()
    create_enum = requests.post(f"{BASE_URL}/enums", json=enum_data)
    assert create_enum.status_code == 201
    enum_id = create_enum.json()["enum_id"]

    value_data = TestData.get_enum_value_data()
    create_value = requests.post(f"{BASE_URL}/enums/{enum_id}/enum_values", json=value_data)
    assert create_value.status_code == 201
    value_id = create_value.json()["enum_value_id"]

    delete_value = requests.delete(f"{BASE_URL}/enum_values/{value_id}")
    assert delete_value.status_code == 200
    assert delete_value.json()["impacted_enum_ids"] == [enum_id]

    requests.delete(f"{BASE_URL}/enums/{enum_id}")


def test_delete_impacted_parsers_for_bitfields():
    parser_name, parser_id = _create_parser()

    create_bitfield = requests.post(
        f"{BASE_URL}/parsers/{parser_id}/bitfields",
        json=TestData.get_bitfield_data(),
    )
    assert create_bitfield.status_code == 201
    bitfield_id = create_bitfield.json()["bitfield_id"]

    delete_bitfield = requests.delete(f"{BASE_URL}/bitfields/{bitfield_id}")
    assert delete_bitfield.status_code == 200
    assert delete_bitfield.json()["impacted_parser_names"] == [parser_name]

    requests.delete(f"{BASE_URL}/parsers/{parser_id}")


def test_delete_impacted_bitfields_for_bitfield_fields():
    create_bitfield = requests.post(f"{BASE_URL}/bitfields", json=TestData.get_bitfield_data())
    assert create_bitfield.status_code == 201
    bitfield_id = create_bitfield.json()["bitfield_id"]

    create_field = requests.post(
        f"{BASE_URL}/bitfields/{bitfield_id}/bitfield_fields",
        json={
            "bitfield_field_name": generate_unique_name("ImpactField"),
            "bitfield_field_description": "Impact description",
            "bitfield_field_note": "Impact note",
            "bitfield_field_type": "enum",
            "bitfield_field_reference_type": "ImpactEnum",
            "bitfield_field_starting_bit": 0,
            "bitfield_field_ending_bit": 0,
        },
    )
    assert create_field.status_code == 201
    field_id = create_field.json()["bitfield_field_id"]

    delete_field = requests.delete(f"{BASE_URL}/bitfield_fields/{field_id}")
    assert delete_field.status_code == 200
    assert delete_field.json()["impacted_bitfield_ids"] == [bitfield_id]

    requests.delete(f"{BASE_URL}/bitfields/{bitfield_id}")


def test_delete_impacted_parsers_for_objects():
    parser_name, parser_id = _create_parser()

    object_data = TestData.get_object_data()
    create_object = requests.post(
        f"{BASE_URL}/parsers/{parser_id}/objects",
        json=object_data,
    )
    assert create_object.status_code == 201
    object_id = create_object.json()["object_id"]

    delete_object = requests.delete(f"{BASE_URL}/objects/{object_id}")
    assert delete_object.status_code == 200
    assert delete_object.json()["impacted_parser_names"] == [parser_name]

    requests.delete(f"{BASE_URL}/parsers/{parser_id}")


def test_delete_impacted_objects_for_object_fields():
    object_data = TestData.get_object_data()
    create_object = requests.post(f"{BASE_URL}/objects", json=object_data)
    assert create_object.status_code == 201
    object_id = create_object.json()["object_id"]

    create_field = requests.post(
        f"{BASE_URL}/objects/{object_id}/object_fields",
        json={
            "object_field_offset": 0,
            "object_field_name": generate_unique_name("ImpactField"),
            "object_field_type": "uint",
            "object_field_size": 8,
        },
    )
    assert create_field.status_code == 201
    field_id = create_field.json()["object_field_id"]

    delete_field = requests.delete(f"{BASE_URL}/object_fields/{field_id}")
    assert delete_field.status_code == 200
    assert delete_field.json()["impacted_object_ids"] == [object_id]

    requests.delete(f"{BASE_URL}/objects/{object_id}")


def test_delete_impacted_parsers_for_switches():
    parser_name = generate_unique_name("ImpactSwitchParser")
    create_parser = requests.post(f"{BASE_URL}/parsers", json={"parser_name": parser_name})
    assert create_parser.status_code == 201
    parser_id = create_parser.json()["parser_id"]

    switch_data = TestData.get_switch_data()
    create_switch = requests.post(
        f"{BASE_URL}/parsers/{parser_id}/switches",
        json=switch_data,
    )
    assert create_switch.status_code == 201
    switch_id = create_switch.json()["switch_id"]

    delete_switch = requests.delete(f"{BASE_URL}/switches/{switch_id}")
    assert delete_switch.status_code == 200
    assert delete_switch.json()["impacted_parser_names"] == [parser_name]

    requests.delete(f"{BASE_URL}/parsers/{parser_id}")


def test_delete_impacted_switches_for_switch_options():
    action_data = TestData.get_switch_action_data()
    action_response = requests.post(f"{BASE_URL}/switch_actions", json=action_data)
    assert action_response.status_code == 201
    action_id = action_response.json()["switch_action_id"]

    option_data = TestData.get_switch_option_data(action_id)
    option_response = requests.post(f"{BASE_URL}/switch_options", json=option_data)
    assert option_response.status_code == 201
    option_id = option_response.json()["switch_option_id"]

    switch_data = TestData.get_switch_data()
    switch_response = requests.post(f"{BASE_URL}/switches", json=switch_data)
    assert switch_response.status_code == 201
    switch_id = switch_response.json()["switch_id"]

    associate_option = requests.put(
        f"{BASE_URL}/switches/{switch_id}/switch_options",
        json={"switch_option_id": option_id},
    )
    assert associate_option.status_code == 204

    delete_option = requests.delete(f"{BASE_URL}/switch_options/{option_id}")
    assert delete_option.status_code == 200
    assert delete_option.json()["impacted_switch_ids"] == [switch_id]

    requests.delete(f"{BASE_URL}/switches/{switch_id}")
    requests.delete(f"{BASE_URL}/switch_actions/{action_id}")


def test_delete_impacted_options_for_switch_actions():
    action_data = TestData.get_switch_action_data()
    action_response = requests.post(f"{BASE_URL}/switch_actions", json=action_data)
    assert action_response.status_code == 201
    action_id = action_response.json()["switch_action_id"]

    option_data = TestData.get_switch_option_data(action_id)
    option_response = requests.post(f"{BASE_URL}/switch_options", json=option_data)
    assert option_response.status_code == 201
    option_id = option_response.json()["switch_option_id"]

    delete_action = requests.delete(f"{BASE_URL}/switch_actions/{action_id}")
    assert delete_action.status_code == 200
    assert delete_action.json()["impacted_switch_option_ids"] == [option_id]

    requests.delete(f"{BASE_URL}/switch_options/{option_id}")


def test_delete_impacted_object_fields_for_inputs():
    object_data = TestData.get_object_data()
    create_object = requests.post(f"{BASE_URL}/objects", json=object_data)
    assert create_object.status_code == 201
    object_id = create_object.json()["object_id"]

    create_field = requests.post(
        f"{BASE_URL}/objects/{object_id}/object_fields",
        json={
            "object_field_offset": 0,
            "object_field_name": generate_unique_name("ImpactField"),
            "object_field_type": "uint",
            "object_field_size": 8,
        },
    )
    assert create_field.status_code == 201
    field_id = create_field.json()["object_field_id"]

    create_input = requests.post(
        f"{BASE_URL}/object_fields/{field_id}/inputs",
        json={"source": "field", "is_additional": False},
    )
    assert create_input.status_code == 201
    input_id = create_input.json()["input_id"]

    delete_input = requests.delete(f"{BASE_URL}/inputs/{input_id}")
    assert delete_input.status_code == 200
    assert delete_input.json()["impacted_object_field_ids"] == [field_id]

    requests.delete(f"{BASE_URL}/object_fields/{field_id}")
    requests.delete(f"{BASE_URL}/objects/{object_id}")


def test_delete_impacted_object_fields_for_until_conditionals():
    object_data = TestData.get_object_data()
    create_object = requests.post(f"{BASE_URL}/objects", json=object_data)
    assert create_object.status_code == 201
    object_id = create_object.json()["object_id"]

    create_field = requests.post(
        f"{BASE_URL}/objects/{object_id}/object_fields",
        json={
            "object_field_offset": 0,
            "object_field_name": generate_unique_name("ImpactField"),
            "object_field_type": "uint",
            "object_field_size": 8,
        },
    )
    assert create_field.status_code == 201
    field_id = create_field.json()["object_field_id"]

    create_until = requests.post(
        f"{BASE_URL}/object_fields/{field_id}/until_conditionals",
        json={"condition_type": "size", "indicator": "len", "minus": 1},
    )
    assert create_until.status_code == 201
    until_id = create_until.json()["until_conditional_id"]

    delete_until = requests.delete(f"{BASE_URL}/until_conditionals/{until_id}")
    assert delete_until.status_code == 200
    assert delete_until.json()["impacted_object_field_ids"] == [field_id]

    requests.delete(f"{BASE_URL}/object_fields/{field_id}")
    requests.delete(f"{BASE_URL}/objects/{object_id}")


def test_delete_impacted_object_fields_for_conditional_fields():
    object_data = TestData.get_object_data()
    create_object = requests.post(f"{BASE_URL}/objects", json=object_data)
    assert create_object.status_code == 201
    object_id = create_object.json()["object_id"]

    create_field = requests.post(
        f"{BASE_URL}/objects/{object_id}/object_fields",
        json={
            "object_field_offset": 0,
            "object_field_name": generate_unique_name("ImpactField"),
            "object_field_type": "uint",
            "object_field_size": 8,
        },
    )
    assert create_field.status_code == 201
    field_id = create_field.json()["object_field_id"]

    create_conditional = requests.post(
        f"{BASE_URL}/object_fields/{field_id}/conditional_fields",
        json={
            "conditional_and": True,
            "conditional_or": False,
            "conditional_tuple_ids": [],
        },
    )
    assert create_conditional.status_code == 201
    conditional_id = create_conditional.json()["conditional_field_id"]

    delete_conditional = requests.delete(f"{BASE_URL}/conditional_fields/{conditional_id}")
    assert delete_conditional.status_code == 200
    assert delete_conditional.json()["impacted_object_field_ids"] == [field_id]

    requests.delete(f"{BASE_URL}/object_fields/{field_id}")
    requests.delete(f"{BASE_URL}/objects/{object_id}")


def test_delete_impacted_conditionals_for_conditional_tuples():
    object_data = TestData.get_object_data()
    create_object = requests.post(f"{BASE_URL}/objects", json=object_data)
    assert create_object.status_code == 201
    object_id = create_object.json()["object_id"]

    create_field = requests.post(
        f"{BASE_URL}/objects/{object_id}/object_fields",
        json={
            "object_field_offset": 0,
            "object_field_name": generate_unique_name("ImpactField"),
            "object_field_type": "uint",
            "object_field_size": 8,
        },
    )
    assert create_field.status_code == 201
    field_id = create_field.json()["object_field_id"]

    create_conditional = requests.post(
        f"{BASE_URL}/object_fields/{field_id}/conditional_fields",
        json={
            "conditional_and": True,
            "conditional_or": False,
            "conditional_tuple_ids": [],
        },
    )
    assert create_conditional.status_code == 201
    conditional_id = create_conditional.json()["conditional_field_id"]

    create_tuple = requests.post(
        f"{BASE_URL}/conditional_fields/{conditional_id}/conditional_tuples",
        json={"indicator": "flag", "operator": "==", "value": 1},
    )
    assert create_tuple.status_code == 201
    tuple_id = create_tuple.json()["conditional_tuple_id"]

    delete_tuple = requests.delete(f"{BASE_URL}/conditional_tuples/{tuple_id}")
    assert delete_tuple.status_code == 200
    assert delete_tuple.json()["impacted_conditional_field_ids"] == [conditional_id]

    requests.delete(f"{BASE_URL}/conditional_fields/{conditional_id}")
    requests.delete(f"{BASE_URL}/object_fields/{field_id}")
    requests.delete(f"{BASE_URL}/objects/{object_id}")
