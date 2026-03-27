import requests

from ..utils import (
    BASE_URL,
    TestData,
    generate_unique_name,
    get_general_scope_id_for_configuration,
    get_general_scope_id_global,
)


def _create_parser_with_configuration(prefix: str = "ScopedParser"):
    parser_name = generate_unique_name(prefix)
    parser_response = requests.post(f"{BASE_URL}/parsers", json={"parser_name": parser_name})
    assert parser_response.status_code == 201
    parser_id = parser_response.json()["parser_id"]

    config_response = requests.post(
        f"{BASE_URL}/parsers/{parser_id}/configuration",
        json=TestData.get_configuration_data(),
    )
    assert config_response.status_code == 201

    configuration_id = config_response.json()["configuration_id"]
    return parser_name, parser_id, configuration_id


def test_parser_configuration_creates_general_scope():
    _, parser_id, configuration_id = _create_parser_with_configuration("GeneralScopeParser")

    response = requests.get(f"{BASE_URL}/configurations/{configuration_id}/scopes")
    assert response.status_code == 200
    payload = response.json()

    assert payload["num_scopes"] >= 1
    assert any(scope["name"] == "general" for scope in payload["scopes"])

    requests.delete(f"{BASE_URL}/parsers/{parser_id}/configuration")
    requests.delete(f"{BASE_URL}/configurations/{configuration_id}")
    requests.delete(f"{BASE_URL}/parsers/{parser_id}")


def test_global_resources_default_to_general_scope():
    enum_data = TestData.get_enum_data()
    enum_data.pop("scope_id", None)
    enum_response = requests.post(f"{BASE_URL}/enums", json=enum_data)
    assert enum_response.status_code == 201
    enum_id = enum_response.json()["enum_id"]

    bitfield_data = TestData.get_bitfield_data()
    bitfield_data.pop("scope_id", None)
    bitfield_response = requests.post(f"{BASE_URL}/bitfields", json=bitfield_data)
    assert bitfield_response.status_code == 201
    bitfield_id = bitfield_response.json()["bitfield_id"]

    object_data = TestData.get_object_data()
    object_data.pop("scope_id", None)
    object_response = requests.post(f"{BASE_URL}/objects", json=object_data)
    assert object_response.status_code == 201
    object_id = object_response.json()["object_id"]

    switch_data = TestData.get_switch_data()
    switch_data.pop("scope_id", None)
    switch_response = requests.post(f"{BASE_URL}/switches", json=switch_data)
    assert switch_response.status_code == 201
    switch_id = switch_response.json()["switch_id"]

    general_scope_id = get_general_scope_id_global()

    enum_payload = requests.get(f"{BASE_URL}/enums/{enum_id}").json()
    bitfield_payload = requests.get(f"{BASE_URL}/bitfields/{bitfield_id}").json()
    object_payload = requests.get(f"{BASE_URL}/objects/{object_id}").json()
    switch_payload = requests.get(f"{BASE_URL}/switches/{switch_id}").json()

    assert enum_payload["scope_id"] == general_scope_id
    assert bitfield_payload["scope_id"] == general_scope_id
    assert object_payload["scope_id"] == general_scope_id
    assert switch_payload["scope_id"] == general_scope_id

    requests.delete(f"{BASE_URL}/enums/{enum_id}")
    requests.delete(f"{BASE_URL}/bitfields/{bitfield_id}")
    requests.delete(f"{BASE_URL}/objects/{object_id}")
    requests.delete(f"{BASE_URL}/switches/{switch_id}")


def test_parser_scoped_resources_accept_explicit_scope_id():
    _, parser_id, configuration_id = _create_parser_with_configuration("ExplicitScopeParser")

    scope_response = requests.post(
        f"{BASE_URL}/configurations/{configuration_id}/scopes",
        json={"name": "packet"},
    )
    assert scope_response.status_code == 201
    scope_id = scope_response.json()["scope_id"]

    enum_payload = {
        **TestData.get_enum_data(),
        "scope_id": scope_id,
    }
    enum_response = requests.post(f"{BASE_URL}/parsers/{parser_id}/enums", json=enum_payload)
    assert enum_response.status_code == 201
    enum_id = enum_response.json()["enum_id"]

    bitfield_payload = {
        **TestData.get_bitfield_data(),
        "scope_id": scope_id,
    }
    bitfield_response = requests.post(
        f"{BASE_URL}/parsers/{parser_id}/bitfields",
        json=bitfield_payload,
    )
    assert bitfield_response.status_code == 201
    bitfield_id = bitfield_response.json()["bitfield_id"]

    object_payload = {
        **TestData.get_object_data(),
        "scope_id": scope_id,
    }
    object_response = requests.post(
        f"{BASE_URL}/parsers/{parser_id}/objects",
        json=object_payload,
    )
    assert object_response.status_code == 201
    object_id = object_response.json()["object_id"]

    switch_payload = {
        **TestData.get_switch_data(),
        "scope_id": scope_id,
    }
    switch_response = requests.post(
        f"{BASE_URL}/parsers/{parser_id}/switches",
        json=switch_payload,
    )
    assert switch_response.status_code == 201
    switch_id = switch_response.json()["switch_id"]

    enum_get = requests.get(f"{BASE_URL}/enums/{enum_id}")
    bitfield_get = requests.get(f"{BASE_URL}/bitfields/{bitfield_id}")
    object_get = requests.get(f"{BASE_URL}/objects/{object_id}")
    switch_get = requests.get(f"{BASE_URL}/switches/{switch_id}")

    assert enum_get.status_code == 200
    assert bitfield_get.status_code == 200
    assert object_get.status_code == 200
    assert switch_get.status_code == 200

    assert enum_get.json()["scope_id"] == scope_id
    assert bitfield_get.json()["scope_id"] == scope_id
    assert object_get.json()["scope_id"] == scope_id
    assert switch_get.json()["scope_id"] == scope_id

    requests.delete(f"{BASE_URL}/enums/{enum_id}")
    requests.delete(f"{BASE_URL}/bitfields/{bitfield_id}")
    requests.delete(f"{BASE_URL}/objects/{object_id}")
    requests.delete(f"{BASE_URL}/switches/{switch_id}")
    requests.delete(f"{BASE_URL}/scopes/{scope_id}")
    requests.delete(f"{BASE_URL}/parsers/{parser_id}/configuration")
    requests.delete(f"{BASE_URL}/configurations/{configuration_id}")
    requests.delete(f"{BASE_URL}/parsers/{parser_id}")
