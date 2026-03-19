import requests

from ..utils import (
    BASE_URL,
    TestData,
    generate_unique_name,
    get_general_scope_id_global,
)


def _create_enum_value():
    value_data = TestData.get_enum_value_data()
    response = requests.post(f"{BASE_URL}/enum_values", json=value_data)
    assert response.status_code == 201
    return response.json()["enum_value_id"], value_data


def test_post_enums_with_all_optional_fields_and_enum_fields():
    value_id_one, _ = _create_enum_value()
    value_id_two, _ = _create_enum_value()

    enum_data = TestData.get_enum_data()
    enum_data["enum_value_ids"] = [value_id_one, value_id_two]

    create_response = requests.post(f"{BASE_URL}/enums", json=enum_data)
    assert create_response.status_code == 201
    enum_id = create_response.json()["enum_id"]

    get_response = requests.get(f"{BASE_URL}/enums/{enum_id}")
    assert get_response.status_code == 200
    retrieved = get_response.json()
    assert retrieved["enum_reference"] == enum_data["enum_reference"]
    assert retrieved["enum_notes"] == enum_data["enum_notes"]
    assert retrieved["enum_endianness"] == enum_data["enum_endianness"]
    assert set(retrieved["enum_value_ids"]) == set(enum_data["enum_value_ids"])
    assert retrieved["scope_id"] == get_general_scope_id_global()

    delete_value_one = requests.delete(f"{BASE_URL}/enum_values/{value_id_one}")
    assert delete_value_one.status_code == 200
    delete_value_two = requests.delete(f"{BASE_URL}/enum_values/{value_id_two}")
    assert delete_value_two.status_code == 200

    delete_enum = requests.delete(f"{BASE_URL}/enums/{enum_id}")
    assert delete_enum.status_code == 200


def test_post_enums_without_optional_fields():
    minimal_payload = {
        "enum_name": generate_unique_name("MinimalEnum"),
        "enum_size": 8,
    }
    create_response = requests.post(f"{BASE_URL}/enums", json=minimal_payload)
    assert create_response.status_code == 201
    enum_id = create_response.json()["enum_id"]

    get_response = requests.get(f"{BASE_URL}/enums/{enum_id}")
    assert get_response.status_code == 200
    retrieved = get_response.json()
    assert retrieved["enum_name"] == minimal_payload["enum_name"]
    assert retrieved["enum_size"] == minimal_payload["enum_size"]
    assert retrieved["enum_reference"] is None
    assert retrieved["enum_notes"] is None
    assert retrieved["enum_endianness"] is None
    assert retrieved["enum_value_ids"] == []
    assert retrieved["scope_id"] == get_general_scope_id_global()

    delete_enum = requests.delete(f"{BASE_URL}/enums/{enum_id}")
    assert delete_enum.status_code == 200
