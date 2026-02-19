import requests

from ..utils import BASE_URL, TestData, generate_unique_name


def test_parser_scoped_enums_roundtrip():
    parser_name = generate_unique_name("Parser")
    create_parser = requests.post(f"{BASE_URL}/parsers", json={"parser_name": parser_name})
    assert create_parser.status_code == 201
    parser_id = create_parser.json()["parser_id"]

    enum_data = TestData.get_enum_data()
    create_enum = requests.post(f"{BASE_URL}/parsers/{parser_name}/enums", json=enum_data)
    assert create_enum.status_code == 201
    enum_id = create_enum.json()["enum_id"]

    list_response = requests.get(f"{BASE_URL}/parsers/{parser_name}/enums")
    assert list_response.status_code == 200
    payload = list_response.json()
    assert payload["number_of_enums"] == 1
    assert payload["enums"][0]["enum_id"] == enum_id

    delete_enum = requests.delete(f"{BASE_URL}/enums/{enum_id}")
    assert delete_enum.status_code == 200
    assert parser_name in delete_enum.json()["impacted_parsers"]

    delete_parser = requests.delete(f"{BASE_URL}/parsers/{parser_name}")
    assert delete_parser.status_code == 204


def test_parser_scoped_enums_missing_parser():
    parser_name = generate_unique_name("MissingParser")
    response = requests.get(f"{BASE_URL}/parsers/{parser_name}/enums")
    assert response.status_code == 404
