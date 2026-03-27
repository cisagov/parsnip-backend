import requests

from ..utils import BASE_URL, TestData, generate_unique_name


def _create_parser():
    parser_name = generate_unique_name("BitfieldParser")
    create_parser = requests.post(f"{BASE_URL}/parsers", json={"parser_name": parser_name})
    assert create_parser.status_code == 201

    return parser_name, create_parser.json()["parser_id"]


def _bitfield_field_payload(prefix: str):
    return {
        "bitfield_field_name": generate_unique_name(prefix),
        "bitfield_field_description": "Bitfield field description",
        "bitfield_field_note": "Bitfield field note",
        "bitfield_field_type": "enum",
        "bitfield_field_reference_type": "ExampleEnum",
        "bitfield_field_starting_bit": 0,
        "bitfield_field_ending_bit": 0,
    }


def test_parser_bitfield_association_roundtrip():
    _, parser_id = _create_parser()

    list_before = requests.get(f"{BASE_URL}/parsers/{parser_id}/bitfields")
    assert list_before.status_code == 200
    assert list_before.json()["num_bitfields"] == 0

    bitfield_data = TestData.get_bitfield_data()
    create_scoped = requests.post(
        f"{BASE_URL}/parsers/{parser_id}/bitfields",
        json=bitfield_data,
    )
    assert create_scoped.status_code == 201
    scoped_id = create_scoped.json()["bitfield_id"]

    list_after = requests.get(f"{BASE_URL}/parsers/{parser_id}/bitfields")
    assert list_after.status_code == 200
    assert list_after.json()["num_bitfields"] == 1
    assert list_after.json()["bitfields"][0]["bitfield_id"] == scoped_id
    assert list_after.json()["bitfields"][0]["scope_id"] == bitfield_data["scope_id"]

    global_create = requests.post(f"{BASE_URL}/bitfields", json=TestData.get_bitfield_data())
    assert global_create.status_code == 201
    global_id = global_create.json()["bitfield_id"]

    associate = requests.put(
        f"{BASE_URL}/parsers/{parser_id}/bitfields",
        json={"bitfield_id": global_id},
    )
    assert associate.status_code == 204

    list_after_assoc = requests.get(f"{BASE_URL}/parsers/{parser_id}/bitfields")
    assert list_after_assoc.status_code == 200
    assert list_after_assoc.json()["num_bitfields"] == 2
    ids = {bf["bitfield_id"] for bf in list_after_assoc.json()["bitfields"]}
    assert scoped_id in ids
    assert global_id in ids
    scope_ids = {bf["scope_id"] for bf in list_after_assoc.json()["bitfields"]}
    assert bitfield_data["scope_id"] in scope_ids

    disassociate = requests.delete(
        f"{BASE_URL}/parsers/{parser_id}/bitfields",
        json={"bitfield_id": global_id},
    )
    assert disassociate.status_code == 204

    list_after_disassoc = requests.get(f"{BASE_URL}/parsers/{parser_id}/bitfields")
    assert list_after_disassoc.status_code == 200
    ids_after = {bf["bitfield_id"] for bf in list_after_disassoc.json()["bitfields"]}
    assert scoped_id in ids_after
    assert global_id not in ids_after

    requests.delete(f"{BASE_URL}/bitfields/{scoped_id}")
    requests.delete(f"{BASE_URL}/bitfields/{global_id}")
    requests.delete(f"{BASE_URL}/parsers/{parser_id}")


def test_bitfield_fields_endpoints():
    create_bitfield = requests.post(f"{BASE_URL}/bitfields", json=TestData.get_bitfield_data())
    assert create_bitfield.status_code == 201
    bitfield_id = create_bitfield.json()["bitfield_id"]
    get_bitfield = requests.get(f"{BASE_URL}/bitfields/{bitfield_id}")
    assert get_bitfield.status_code == 200
    assert "scope_id" in get_bitfield.json()

    field_payload = _bitfield_field_payload("BitfieldField")
    create_field = requests.post(f"{BASE_URL}/bitfield_fields", json=field_payload)
    assert create_field.status_code == 201
    field_id = create_field.json()["bitfield_field_id"]

    associate = requests.put(
        f"{BASE_URL}/bitfields/{bitfield_id}/bitfield_fields",
        json={"bitfield_field_id": field_id},
    )
    assert associate.status_code == 204

    list_fields = requests.get(f"{BASE_URL}/bitfields/{bitfield_id}/bitfield_fields")
    assert list_fields.status_code == 200
    list_fields_payload = list_fields.json()
    assert list_fields_payload["num_bitfield_fields"] == 1
    assert any(f["bitfield_field_id"] == field_id for f in list_fields_payload["bitfield_fields"])

    disassociate = requests.delete(
        f"{BASE_URL}/bitfields/{bitfield_id}/bitfield_fields",
        json={"bitfield_field_id": field_id},
    )
    assert disassociate.status_code == 204

    list_after = requests.get(f"{BASE_URL}/bitfields/{bitfield_id}/bitfield_fields")
    assert list_after.status_code == 200
    list_after_payload = list_after.json()
    assert list_after_payload["num_bitfield_fields"] == 0
    assert all(f["bitfield_field_id"] != field_id for f in list_after_payload["bitfield_fields"])

    create_attached = requests.post(
        f"{BASE_URL}/bitfields/{bitfield_id}/bitfield_fields",
        json={
            **_bitfield_field_payload("AttachedField"),
            "bitfield_field_starting_bit": 1,
            "bitfield_field_ending_bit": 1,
        },
    )
    assert create_attached.status_code == 201
    attached_id = create_attached.json()["bitfield_field_id"]

    get_field = requests.get(f"{BASE_URL}/bitfield_fields/{attached_id}")
    assert get_field.status_code == 200
    assert get_field.json()["bitfield_field_name"]
    assert "bitfield_id" not in get_field.json()
    assert "field_scope" not in get_field.json()

    delete_field = requests.delete(f"{BASE_URL}/bitfield_fields/{attached_id}")
    assert delete_field.status_code == 200
    assert delete_field.json()["impacted_bitfield_ids"] == [bitfield_id]

    create_preserved = requests.post(
        f"{BASE_URL}/bitfields/{bitfield_id}/bitfield_fields",
        json={
            **_bitfield_field_payload("PreservedField"),
            "bitfield_field_starting_bit": 2,
            "bitfield_field_ending_bit": 2,
        },
    )
    assert create_preserved.status_code == 201
    preserved_id = create_preserved.json()["bitfield_field_id"]

    requests.delete(f"{BASE_URL}/bitfield_fields/{field_id}")
    delete_bitfield = requests.delete(f"{BASE_URL}/bitfields/{bitfield_id}")
    assert delete_bitfield.status_code == 200

    preserved_field = requests.get(f"{BASE_URL}/bitfield_fields/{preserved_id}")
    assert preserved_field.status_code == 200
    requests.delete(f"{BASE_URL}/bitfield_fields/{preserved_id}")
