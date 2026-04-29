import requests

from ..utils import BASE_URL, TestData, generate_unique_name


MAX_UNSIGNED_64 = 18446744073709551615


def _create_enum(size=8):
    payload = TestData.get_enum_data()
    payload["enum_size"] = size
    response = requests.post(f"{BASE_URL}/enums", json=payload)
    assert response.status_code == 201
    return response.json()["enum_id"], payload


def _enum_value_payload(value, name_prefix="EnumValue"):
    payload = TestData.get_enum_value_data()
    payload["enum_value_name"] = generate_unique_name(name_prefix)
    payload["enum_value"] = value
    return payload


def _create_enum_value(value):
    response = requests.post(f"{BASE_URL}/enum_values", json=_enum_value_payload(value))
    assert response.status_code == 201
    return response.json()["enum_value_id"]


def _create_bitfield(size=16):
    payload = TestData.get_bitfield_data()
    payload["bitfield_size"] = size
    response = requests.post(f"{BASE_URL}/bitfields", json=payload)
    assert response.status_code == 201
    return response.json()["bitfield_id"], payload


def _bitfield_field_payload(start, end, name_prefix="BitfieldField"):
    return {
        "bitfield_field_name": generate_unique_name(name_prefix),
        "bitfield_field_description": "Field description",
        "bitfield_field_note": "Field note",
        "bitfield_field_type": "uint",
        "bitfield_field_reference_type": "uint",
        "bitfield_field_starting_bit": start,
        "bitfield_field_ending_bit": end,
    }


def _create_bitfield_field(start, end):
    response = requests.post(
        f"{BASE_URL}/bitfield_fields",
        json=_bitfield_field_payload(start, end),
    )
    assert response.status_code == 201
    return response.json()["bitfield_field_id"]


def test_enum_value_must_be_integer_and_serializes_as_integer():
    enum_id, _ = _create_enum(size=8)
    value_id = None
    try:
        invalid = requests.post(
            f"{BASE_URL}/enums/{enum_id}/enum_values",
            json=_enum_value_payload("not-a-number"),
        )
        assert invalid.status_code == 400
        assert "integer" in invalid.json()["error"]

        created = requests.post(
            f"{BASE_URL}/enums/{enum_id}/enum_values",
            json=_enum_value_payload(7),
        )
        assert created.status_code == 201
        value_id = created.json()["enum_value_id"]

        retrieved = requests.get(f"{BASE_URL}/enum_values/{value_id}")
        assert retrieved.status_code == 200
        assert retrieved.json()["enum_value"] == 7
    finally:
        if value_id is not None:
            requests.delete(f"{BASE_URL}/enum_values/{value_id}")
        requests.delete(f"{BASE_URL}/enums/{enum_id}")


def test_enum_value_range_is_checked_against_parent_enum_size():
    enum_id, _ = _create_enum(size=8)
    value_id = _create_enum_value(256)
    try:
        associate = requests.put(
            f"{BASE_URL}/enums/{enum_id}/enum_values",
            json={"enum_value_id": value_id},
        )
        assert associate.status_code == 400
        assert "out of range" in associate.json()["error"]
    finally:
        requests.delete(f"{BASE_URL}/enum_values/{value_id}")
        requests.delete(f"{BASE_URL}/enums/{enum_id}")


def test_enum_value_supports_unsigned_64_bit_boundary():
    enum_id, _ = _create_enum(size=64)
    value_id = None
    try:
        created = requests.post(
            f"{BASE_URL}/enums/{enum_id}/enum_values",
            json=_enum_value_payload(MAX_UNSIGNED_64),
        )
        assert created.status_code == 201
        value_id = created.json()["enum_value_id"]

        retrieved = requests.get(f"{BASE_URL}/enum_values/{value_id}")
        assert retrieved.status_code == 200
        assert retrieved.json()["enum_value"] == MAX_UNSIGNED_64

        too_large = requests.post(
            f"{BASE_URL}/enum_values",
            json=_enum_value_payload(MAX_UNSIGNED_64 + 1),
        )
        assert too_large.status_code == 400
        assert "unsigned 64-bit integer" in too_large.json()["error"]
    finally:
        if value_id is not None:
            requests.delete(f"{BASE_URL}/enum_values/{value_id}")
        requests.delete(f"{BASE_URL}/enums/{enum_id}")


def test_enum_values_in_same_enum_must_not_duplicate_numbers():
    enum_id, _ = _create_enum(size=8)
    value_id = None
    try:
        first = requests.post(
            f"{BASE_URL}/enums/{enum_id}/enum_values",
            json=_enum_value_payload(1, "EnumValueOne"),
        )
        assert first.status_code == 201
        value_id = first.json()["enum_value_id"]

        duplicate = requests.post(
            f"{BASE_URL}/enums/{enum_id}/enum_values",
            json=_enum_value_payload(1, "EnumValueDuplicate"),
        )
        assert duplicate.status_code == 400
        assert "duplicate enum_value 1" in duplicate.json()["error"]
    finally:
        if value_id is not None:
            requests.delete(f"{BASE_URL}/enum_values/{value_id}")
        requests.delete(f"{BASE_URL}/enums/{enum_id}")


def test_enum_bulk_value_assignment_rejects_duplicate_numbers():
    value_one = _create_enum_value(1)
    value_two = _create_enum_value(1)
    enum_payload = TestData.get_enum_data()
    enum_payload["enum_value_ids"] = [value_one, value_two]

    create = requests.post(f"{BASE_URL}/enums", json=enum_payload)
    assert create.status_code == 400
    assert "duplicate enum_value 1" in create.json()["error"]

    requests.delete(f"{BASE_URL}/enum_values/{value_one}")
    requests.delete(f"{BASE_URL}/enum_values/{value_two}")


def test_enum_size_update_rejects_existing_values_outside_new_range():
    enum_id, enum_payload = _create_enum(size=8)
    value_id = None
    try:
        created = requests.post(
            f"{BASE_URL}/enums/{enum_id}/enum_values",
            json=_enum_value_payload(16),
        )
        assert created.status_code == 201
        value_id = created.json()["enum_value_id"]

        enum_payload["enum_size"] = 4
        update = requests.put(f"{BASE_URL}/enums/{enum_id}", json=enum_payload)
        assert update.status_code == 400
        assert "out of range" in update.json()["error"]
    finally:
        if value_id is not None:
            requests.delete(f"{BASE_URL}/enum_values/{value_id}")
        requests.delete(f"{BASE_URL}/enums/{enum_id}")


def test_bitfield_field_bits_must_fit_parent_bitfield_size():
    bitfield_id, _ = _create_bitfield(size=16)
    try:
        out_of_range = requests.post(
            f"{BASE_URL}/bitfields/{bitfield_id}/bitfield_fields",
            json=_bitfield_field_payload(16, 16),
        )
        assert out_of_range.status_code == 400
        assert "out of range" in out_of_range.json()["error"]
    finally:
        requests.delete(f"{BASE_URL}/bitfields/{bitfield_id}")


def test_bitfield_fields_in_same_bitfield_must_not_overlap():
    bitfield_id, _ = _create_bitfield(size=16)
    field_id = None
    try:
        first = requests.post(
            f"{BASE_URL}/bitfields/{bitfield_id}/bitfield_fields",
            json=_bitfield_field_payload(0, 3, "FirstField"),
        )
        assert first.status_code == 201
        field_id = first.json()["bitfield_field_id"]

        overlap = requests.post(
            f"{BASE_URL}/bitfields/{bitfield_id}/bitfield_fields",
            json=_bitfield_field_payload(3, 4, "OverlapField"),
        )
        assert overlap.status_code == 400
        assert "overlapping fields" in overlap.json()["error"]
    finally:
        requests.delete(f"{BASE_URL}/bitfields/{bitfield_id}")
        if field_id is not None:
            requests.delete(f"{BASE_URL}/bitfield_fields/{field_id}")


def test_bitfield_bulk_field_assignment_rejects_overlaps():
    field_one = _create_bitfield_field(0, 3)
    field_two = _create_bitfield_field(2, 4)
    bitfield_payload = TestData.get_bitfield_data()
    bitfield_payload["bitfield_field_ids"] = [field_one, field_two]

    create = requests.post(f"{BASE_URL}/bitfields", json=bitfield_payload)
    assert create.status_code == 400
    assert "overlapping fields" in create.json()["error"]

    requests.delete(f"{BASE_URL}/bitfield_fields/{field_one}")
    requests.delete(f"{BASE_URL}/bitfield_fields/{field_two}")


def test_bitfield_field_update_rejects_new_overlap():
    bitfield_id, _ = _create_bitfield(size=16)
    first_id = None
    second_id = None
    try:
        first = requests.post(
            f"{BASE_URL}/bitfields/{bitfield_id}/bitfield_fields",
            json=_bitfield_field_payload(0, 3, "FirstField"),
        )
        assert first.status_code == 201
        first_id = first.json()["bitfield_field_id"]

        second = requests.post(
            f"{BASE_URL}/bitfields/{bitfield_id}/bitfield_fields",
            json=_bitfield_field_payload(4, 5, "SecondField"),
        )
        assert second.status_code == 201
        second_id = second.json()["bitfield_field_id"]

        update_payload = _bitfield_field_payload(2, 5, "SecondFieldUpdated")
        update = requests.put(
            f"{BASE_URL}/bitfield_fields/{second_id}",
            json=update_payload,
        )
        assert update.status_code == 400
        assert "overlapping fields" in update.json()["error"]
    finally:
        requests.delete(f"{BASE_URL}/bitfields/{bitfield_id}")
        if first_id is not None:
            requests.delete(f"{BASE_URL}/bitfield_fields/{first_id}")
        if second_id is not None:
            requests.delete(f"{BASE_URL}/bitfield_fields/{second_id}")


def test_bitfield_size_update_rejects_existing_fields_outside_new_range():
    bitfield_id, bitfield_payload = _create_bitfield(size=16)
    field_id = None
    try:
        field = requests.post(
            f"{BASE_URL}/bitfields/{bitfield_id}/bitfield_fields",
            json=_bitfield_field_payload(8, 15),
        )
        assert field.status_code == 201
        field_id = field.json()["bitfield_field_id"]

        bitfield_payload["bitfield_size"] = 8
        update = requests.put(f"{BASE_URL}/bitfields/{bitfield_id}", json=bitfield_payload)
        assert update.status_code == 400
        assert "out of range" in update.json()["error"]
    finally:
        requests.delete(f"{BASE_URL}/bitfields/{bitfield_id}")
        if field_id is not None:
            requests.delete(f"{BASE_URL}/bitfield_fields/{field_id}")
