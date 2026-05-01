import requests

from ..utils import BASE_URL, TestData, generate_unique_name


def _create_parser():
    parser_name = generate_unique_name("ObjectParser")
    create_parser = requests.post(f"{BASE_URL}/parsers", json={"parser_name": parser_name})
    assert create_parser.status_code == 201

    return parser_name, create_parser.json()["parser_id"]

def test_parser_objects_association_roundtrip():
    _, parser_id = _create_parser()

    list_before = requests.get(f"{BASE_URL}/parsers/{parser_id}/objects")
    assert list_before.status_code == 200
    assert list_before.json()["num_objects"] == 0

    object_data = TestData.get_object_data()
    create_scoped = requests.post(
        f"{BASE_URL}/parsers/{parser_id}/objects",
        json=object_data,
    )
    assert create_scoped.status_code == 201
    scoped_id = create_scoped.json()["object_id"]

    list_after = requests.get(f"{BASE_URL}/parsers/{parser_id}/objects")
    assert list_after.status_code == 200
    assert list_after.json()["num_objects"] == 1
    assert list_after.json()["objects"][0]["object_id"] == scoped_id
    assert list_after.json()["objects"][0]["scope_id"] == object_data["scope_id"]

    global_create = requests.post(f"{BASE_URL}/objects", json=TestData.get_object_data())
    assert global_create.status_code == 201
    global_id = global_create.json()["object_id"]

    associate = requests.put(
        f"{BASE_URL}/parsers/{parser_id}/objects",
        json={"object_id": global_id},
    )
    assert associate.status_code == 204

    list_after_assoc = requests.get(f"{BASE_URL}/parsers/{parser_id}/objects")
    assert list_after_assoc.status_code == 200
    ids = {obj["object_id"] for obj in list_after_assoc.json()["objects"]}
    assert scoped_id in ids
    assert global_id in ids
    scope_ids = {obj["scope_id"] for obj in list_after_assoc.json()["objects"]}
    assert object_data["scope_id"] in scope_ids

    disassociate = requests.delete(
        f"{BASE_URL}/parsers/{parser_id}/objects",
        json={"object_id": global_id},
    )
    assert disassociate.status_code == 204

    list_after_disassoc = requests.get(f"{BASE_URL}/parsers/{parser_id}/objects")
    assert list_after_disassoc.status_code == 200
    ids_after = {obj["object_id"] for obj in list_after_disassoc.json()["objects"]}
    assert scoped_id in ids_after
    assert global_id not in ids_after

    requests.delete(f"{BASE_URL}/objects/{scoped_id}")
    requests.delete(f"{BASE_URL}/objects/{global_id}")
    requests.delete(f"{BASE_URL}/parsers/{parser_id}")


def test_object_fields_and_inputs_endpoints():
    object_data = TestData.get_object_data()
    create_object = requests.post(f"{BASE_URL}/objects", json=object_data)
    assert create_object.status_code == 201
    object_id = create_object.json()["object_id"]
    get_object = requests.get(f"{BASE_URL}/objects/{object_id}")
    assert get_object.status_code == 200
    assert get_object.json()["scope_id"] == object_data["scope_id"]

    field_payload = {
        "object_field_offset": 0,
        "object_field_name": generate_unique_name("Field"),
        "object_field_type": "uint",
        "object_field_size": 8,
    }
    create_field = requests.post(f"{BASE_URL}/object_fields", json=field_payload)
    assert create_field.status_code == 201
    field_id = create_field.json()["object_field_id"]

    associate = requests.put(
        f"{BASE_URL}/objects/{object_id}/object_fields",
        json={"object_field_id": field_id},
    )
    assert associate.status_code == 204

    list_fields = requests.get(f"{BASE_URL}/objects/{object_id}/object_fields")
    assert list_fields.status_code == 200
    field_entry = next(f for f in list_fields.json()["object_fields"] if f["object_field_id"] == field_id)
    assert "input_ids" in field_entry
    assert "conditional_field_ids" in field_entry
    assert "until_conditional_ids" in field_entry

    disassociate = requests.delete(
        f"{BASE_URL}/objects/{object_id}/object_fields",
        json={"object_field_id": field_id},
    )
    assert disassociate.status_code == 204

    list_after = requests.get(f"{BASE_URL}/objects/{object_id}/object_fields")
    assert list_after.status_code == 200
    assert all(f["object_field_id"] != field_id for f in list_after.json()["object_fields"])

    create_attached = requests.post(
        f"{BASE_URL}/objects/{object_id}/object_fields",
        json={
            "object_field_offset": 1,
            "object_field_name": generate_unique_name("AttachedField"),
            "object_field_type": "uint",
            "object_field_size": 8,
        },
    )
    assert create_attached.status_code == 201
    attached_id = create_attached.json()["object_field_id"]

    get_field = requests.get(f"{BASE_URL}/object_fields/{attached_id}")
    assert get_field.status_code == 200
    assert get_field.json()["object_field_name"]

    create_input = requests.post(
        f"{BASE_URL}/object_fields/{attached_id}/inputs",
        json={"source": "field", "is_additional": False},
    )
    assert create_input.status_code == 201
    input_id = create_input.json()["input_id"]

    list_inputs = requests.get(f"{BASE_URL}/object_fields/{attached_id}/inputs")
    assert list_inputs.status_code == 200
    assert list_inputs.json()["num_inputs"] == 1

    delete_input = requests.delete(f"{BASE_URL}/inputs/{input_id}")
    assert delete_input.status_code == 200
    assert delete_input.json()["impacted_object_field_ids"] == [attached_id]

    delete_field = requests.delete(f"{BASE_URL}/object_fields/{attached_id}")
    assert delete_field.status_code == 200
    assert delete_field.json()["impacted_object_ids"] == [object_id]

    requests.delete(f"{BASE_URL}/object_fields/{field_id}")
    requests.delete(f"{BASE_URL}/objects/{object_id}")


def test_object_field_type_and_element_type_validation():
    create_object = requests.post(f"{BASE_URL}/objects", json=TestData.get_object_data())
    assert create_object.status_code == 201
    object_id = create_object.json()["object_id"]

    # type=list without element_type rejected
    list_no_elem = requests.post(
        f"{BASE_URL}/objects/{object_id}/object_fields",
        json={
            "object_field_offset": 1,
            "object_field_name": generate_unique_name("ListMissingElem"),
            "object_field_type": "list",
        },
    )
    assert list_no_elem.status_code == 400

    # Non-list type with element_type set is rejected
    nonlist_with_elem = requests.post(
        f"{BASE_URL}/objects/{object_id}/object_fields",
        json={
            "object_field_offset": 2,
            "object_field_name": generate_unique_name("NonListWithElem"),
            "object_field_type": "uint",
            "object_field_size": 8,
            "object_field_element_type": "uint",
        },
    )
    assert nonlist_with_elem.status_code == 400

    # element_type outside VALID_FIELD_TYPES rejected
    bad_elem = requests.post(
        f"{BASE_URL}/objects/{object_id}/object_fields",
        json={
            "object_field_offset": 3,
            "object_field_name": generate_unique_name("BadElem"),
            "object_field_type": "list",
            "object_field_element_type": "not-a-real-type",
        },
    )
    assert bad_elem.status_code == 400

    # Valid list-of-uint accepted
    valid_list = requests.post(
        f"{BASE_URL}/objects/{object_id}/object_fields",
        json={
            "object_field_offset": 4,
            "object_field_name": generate_unique_name("GoodList"),
            "object_field_type": "list",
            "object_field_element_type": "uint",
        },
    )
    assert valid_list.status_code == 201
    field_id = valid_list.json()["object_field_id"]

    requests.delete(f"{BASE_URL}/object_fields/{field_id}")
    requests.delete(f"{BASE_URL}/objects/{object_id}")


def test_object_field_offsets_must_be_unique_within_object():
    create_object = requests.post(f"{BASE_URL}/objects", json=TestData.get_object_data())
    assert create_object.status_code == 201
    object_id = create_object.json()["object_id"]

    first = requests.post(
        f"{BASE_URL}/objects/{object_id}/object_fields",
        json={
            "object_field_offset": 7,
            "object_field_name": generate_unique_name("FirstOffset"),
            "object_field_type": "uint",
            "object_field_size": 8,
        },
    )
    assert first.status_code == 201
    first_id = first.json()["object_field_id"]

    duplicate = requests.post(
        f"{BASE_URL}/objects/{object_id}/object_fields",
        json={
            "object_field_offset": 7,
            "object_field_name": generate_unique_name("DuplicateOffset"),
            "object_field_type": "uint",
            "object_field_size": 8,
        },
    )
    assert duplicate.status_code == 400
    assert "must be unique within the object" in duplicate.json()["error"]

    requests.delete(f"{BASE_URL}/object_fields/{first_id}")
    requests.delete(f"{BASE_URL}/objects/{object_id}")

def test_parser_object_create_with_dependency_ids():
    _, parser_id = _create_parser()

    create_dependency = requests.post(f"{BASE_URL}/dependencies", json=TestData.get_dependency_data())
    assert create_dependency.status_code == 201
    dependency_id = create_dependency.json()["dependency_id"]

    object_data = TestData.get_object_data()
    create_object = requests.post(
        f"{BASE_URL}/parsers/{parser_id}/objects",
        json={
            **object_data,
            "dependency_ids": [dependency_id],
        },
    )
    assert create_object.status_code == 400

    requests.delete(f"{BASE_URL}/dependencies/{dependency_id}")
    requests.delete(f"{BASE_URL}/parsers/{parser_id}")


def test_object_dependencies_are_associated_only_via_dependency_routes():
    create_object = requests.post(f"{BASE_URL}/objects", json=TestData.get_object_data())
    assert create_object.status_code == 201
    object_id = create_object.json()["object_id"]

    create_dependency = requests.post(f"{BASE_URL}/dependencies", json=TestData.get_dependency_data())
    assert create_dependency.status_code == 201
    dependency_id = create_dependency.json()["dependency_id"]

    associate_dependency = requests.put(
        f"{BASE_URL}/objects/{object_id}/dependencies",
        json={"dependency_id": dependency_id},
    )
    assert associate_dependency.status_code == 204

    dependencies_response = requests.get(f"{BASE_URL}/objects/{object_id}/dependencies")
    assert dependencies_response.status_code == 200
    assert dependencies_response.json()["num_dependencies"] == 1
    assert dependencies_response.json()["dependencies"][0]["dependency_id"] == dependency_id

    object_field_payload = {
        "object_field_offset": 2,
        "object_field_name": generate_unique_name("RejectedDependencyField"),
        "object_field_type": "uint",
        "dependency_ids": [dependency_id],
    }
    rejected_field = requests.post(
        f"{BASE_URL}/objects/{object_id}/object_fields",
        json=object_field_payload,
    )
    assert rejected_field.status_code == 400

    delete_dependency = requests.delete(f"{BASE_URL}/dependencies/{dependency_id}")
    assert delete_dependency.status_code == 200
    assert delete_dependency.json()["impacted_object_ids"] == [object_id]

    requests.delete(f"{BASE_URL}/objects/{object_id}")
