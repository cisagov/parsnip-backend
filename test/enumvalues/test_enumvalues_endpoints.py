import requests

from ..utils import BASE_URL, TestData


def _create_enum():
    enum_data = TestData.get_enum_data()
    response = requests.post(f"{BASE_URL}/enums", json=enum_data)
    assert response.status_code == 201
    return response.json()["enum_id"], enum_data


def test_enumvalues_nested_endpoints():
    enum_id, _ = _create_enum()

    value_data = TestData.get_enum_value_data()
    create_value = requests.post(f"{BASE_URL}/enums/{enum_id}/enum_values", json=value_data)
    assert create_value.status_code == 201
    value_id = create_value.json()["enum_value_id"]

    list_response = requests.get(f"{BASE_URL}/enums/{enum_id}/enum_values")
    assert list_response.status_code == 200
    payload = list_response.json()
    assert payload["num_enum_values"] == 1
    assert payload["enum_values"][0]["enum_value_id"] == value_id

    delete_value = requests.delete(f"{BASE_URL}/enum_values/{value_id}")
    assert delete_value.status_code == 200

    delete_enum = requests.delete(f"{BASE_URL}/enums/{enum_id}")
    assert delete_enum.status_code == 200


def test_enumvalues_global_endpoints():
    enum_id, _ = _create_enum()

    value_data = TestData.get_enum_value_data()

    create_value = requests.post(f"{BASE_URL}/enum_values", json=value_data)
    assert create_value.status_code == 201
    value_id = create_value.json()["enum_value_id"]

    list_response = requests.get(f"{BASE_URL}/enum_values")
    assert list_response.status_code == 200
    payload = list_response.json()
    assert "enum_values" in payload
    assert any(ev["enum_value_id"] == value_id for ev in payload["enum_values"])

    get_response = requests.get(f"{BASE_URL}/enum_values/{value_id}")
    assert get_response.status_code == 200
    retrieved = get_response.json()
    assert retrieved["enum_value_name"] == value_data["enum_value_name"]
    assert retrieved["enum_value"] == value_data["enum_value"]
    assert retrieved["enum_log_value"] == value_data["enum_log_value"]

    update_payload = {
        "enum_value_name": value_data["enum_value_name"],
        "enum_value": "2",
        "enum_log_value": "ENUM_TWO",
        "enum_value_note": "Updated",
    }
    update_response = requests.put(f"{BASE_URL}/enum_values/{value_id}", json=update_payload)
    assert update_response.status_code == 204

    delete_value = requests.delete(f"{BASE_URL}/enum_values/{value_id}")
    assert delete_value.status_code == 200

    delete_enum = requests.delete(f"{BASE_URL}/enums/{enum_id}")
    assert delete_enum.status_code == 200


def test_enumvalues_global_endpoints_reject_child_side_enum_id():
    enum_id, _ = _create_enum()

    value_data = TestData.get_enum_value_data()
    value_data["enum_id"] = enum_id

    create_value = requests.post(f"{BASE_URL}/enum_values", json=value_data)
    assert create_value.status_code == 400

    delete_enum = requests.delete(f"{BASE_URL}/enums/{enum_id}")
    assert delete_enum.status_code == 200


def test_enumvalues_association_endpoints():
    enum_id, _ = _create_enum()

    value_data = TestData.get_enum_value_data()
    create_value = requests.post(f"{BASE_URL}/enum_values", json=value_data)
    assert create_value.status_code == 201
    value_id = create_value.json()["enum_value_id"]

    associate = requests.put(
        f"{BASE_URL}/enums/{enum_id}/enum_values",
        json={"enum_value_id": value_id},
    )
    assert associate.status_code == 204

    list_response = requests.get(f"{BASE_URL}/enums/{enum_id}/enum_values")
    assert list_response.status_code == 200
    payload = list_response.json()
    assert payload["num_enum_values"] == 1

    disassociate = requests.delete(
        f"{BASE_URL}/enums/{enum_id}/enum_values",
        json={"enum_value_id": value_id},
    )
    assert disassociate.status_code == 204

    list_after = requests.get(f"{BASE_URL}/enums/{enum_id}/enum_values")
    assert list_after.status_code == 200
    assert list_after.json()["num_enum_values"] == 0

    requests.delete(f"{BASE_URL}/enum_values/{value_id}")
    requests.delete(f"{BASE_URL}/enums/{enum_id}")


def test_enumvalues_survive_enum_deletion():
    enum_id, _ = _create_enum()

    value_data = TestData.get_enum_value_data()
    create_value = requests.post(f"{BASE_URL}/enums/{enum_id}/enum_values", json=value_data)
    assert create_value.status_code == 201
    value_id = create_value.json()["enum_value_id"]

    delete_enum = requests.delete(f"{BASE_URL}/enums/{enum_id}")
    assert delete_enum.status_code == 200

    get_value = requests.get(f"{BASE_URL}/enum_values/{value_id}")
    assert get_value.status_code == 200
    assert get_value.json()["enum_value_id"] == value_id

    delete_value = requests.delete(f"{BASE_URL}/enum_values/{value_id}")
    assert delete_value.status_code == 200
    assert delete_value.json()["impacted_enum_ids"] == []
