import requests

from ..utils import BASE_URL, TestData, generate_unique_name


class TestConfigurationAssociations:
    def test_configuration_association_endpoints(self):
        parser_name = generate_unique_name("ConfigAssocParser")
        create_parser = requests.post(f"{BASE_URL}/parsers", json={"parser_name": parser_name})
        assert create_parser.status_code == 201
        parser_id = create_parser.json()["parser_id"]

        config_data = TestData.get_configuration_data()
        create_resp = requests.post(
            f"{BASE_URL}/parsers/{parser_id}/configuration",
            json=config_data,
        )
        assert create_resp.status_code == 201
        configuration_id = create_resp.json()["configuration_id"]

        config_list = requests.get(f"{BASE_URL}/configurations")
        assert config_list.status_code == 200
        assert any(
            config["configuration_id"] == configuration_id
            for config in config_list.json()["configurations"]
        )

        config_item = requests.get(f"{BASE_URL}/configurations/{configuration_id}")
        assert config_item.status_code == 200
        assert config_item.json()["configuration_id"] == configuration_id

        update_config = requests.put(
            f"{BASE_URL}/configurations/{configuration_id}",
            json={"short_description": "Updated through top-level route"},
        )
        assert update_config.status_code == 200

        get_updated_config = requests.get(f"{BASE_URL}/configurations/{configuration_id}")
        assert get_updated_config.status_code == 200
        assert get_updated_config.json()["short_description"] == "Updated through top-level route"

        add_pt = requests.post(
            f"{BASE_URL}/configurations/{configuration_id}/port_tuples",
            json={"number": 80, "tcp_or_udp": "tcp"},
        )
        assert add_pt.status_code == 201
        port_tuple_id = add_pt.json()["port_tuple_id"]

        get_pt = requests.get(f"{BASE_URL}/configurations/{configuration_id}/port_tuples")
        assert get_pt.status_code == 200
        assert any(pt["port_tuple_id"] == port_tuple_id for pt in get_pt.json()["port_tuples"])

        core_pt = requests.post(
            f"{BASE_URL}/port_tuples",
            json={"number": 443, "tcp_or_udp": "tcp"},
        )
        assert core_pt.status_code == 201
        existing_pt_id = core_pt.json()["port_tuple_id"]

        assoc_pt = requests.put(
            f"{BASE_URL}/configurations/{configuration_id}/port_tuples",
            json={"port_tuple_id": existing_pt_id},
        )
        assert assoc_pt.status_code == 204

        disassoc_pt = requests.delete(
            f"{BASE_URL}/configurations/{configuration_id}/port_tuples",
            json={"port_tuple_id": port_tuple_id},
        )
        assert disassoc_pt.status_code == 204

        get_pt_after = requests.get(f"{BASE_URL}/configurations/{configuration_id}/port_tuples")
        assert get_pt_after.status_code == 200
        assert all(
            pt["port_tuple_id"] != port_tuple_id
            for pt in get_pt_after.json()["port_tuples"]
        )

        add_scope = requests.post(
            f"{BASE_URL}/configurations/{configuration_id}/scopes",
            json={"name": "test-scope"},
        )
        assert add_scope.status_code == 201
        scope_id = add_scope.json()["scope_id"]

        get_scopes = requests.get(f"{BASE_URL}/configurations/{configuration_id}/scopes")
        assert get_scopes.status_code == 200
        assert any(scope["scope_id"] == scope_id for scope in get_scopes.json()["scopes"])

        assoc_scope = requests.put(
            f"{BASE_URL}/configurations/{configuration_id}/scopes",
            json={"scope_id": scope_id},
        )
        assert assoc_scope.status_code == 204

        disassoc_scope = requests.delete(
            f"{BASE_URL}/configurations/{configuration_id}/scopes",
            json={"scope_id": scope_id},
        )
        assert disassoc_scope.status_code == 204

        add_ut = requests.post(
            f"{BASE_URL}/configurations/{configuration_id}/user_types",
            json={
                "type_name": "TestType",
                "function_name": "parse_test",
                "return_type": "uint",
            },
        )
        assert add_ut.status_code == 201
        user_type_id = add_ut.json()["user_type_id"]

        get_ut = requests.get(f"{BASE_URL}/configurations/{configuration_id}/user_types")
        assert get_ut.status_code == 200
        assert any(ut["user_type_id"] == user_type_id for ut in get_ut.json()["user_types"])

        assoc_ut = requests.put(
            f"{BASE_URL}/configurations/{configuration_id}/user_types",
            json={"user_type_id": user_type_id},
        )
        assert assoc_ut.status_code == 204

        disassoc_ut = requests.delete(
            f"{BASE_URL}/configurations/{configuration_id}/user_types",
            json={"user_type_id": user_type_id},
        )
        assert disassoc_ut.status_code == 204

        add_cp = requests.post(
            f"{BASE_URL}/configurations/{configuration_id}/copyright_entries",
            json={
                "copyright_holder_name": "Test Org",
                "copyright_contact_email": "test@example.com",
                "license": "MIT",
            },
        )
        assert add_cp.status_code == 201
        copyright_id = add_cp.json()["copyright_id"]

        get_cp = requests.get(f"{BASE_URL}/configurations/{configuration_id}/copyright_entries")
        assert get_cp.status_code == 200
        assert get_cp.json()["num_copyright_entries"] == 1
        assert get_cp.json()["copyright_entries"][0]["configuration_id"] == configuration_id

        assoc_cp = requests.put(
            f"{BASE_URL}/configurations/{configuration_id}/copyright_entries",
            json={"copyright_id": copyright_id},
        )
        assert assoc_cp.status_code == 204

        disassoc_cp = requests.delete(
            f"{BASE_URL}/configurations/{configuration_id}/copyright_entries",
            json={"copyright_id": copyright_id},
        )
        assert disassoc_cp.status_code == 204

        core_pt_list = requests.get(f"{BASE_URL}/port_tuples")
        assert core_pt_list.status_code == 200

        core_pt_item = requests.get(f"{BASE_URL}/port_tuples/{existing_pt_id}")
        assert core_pt_item.status_code == 200

        update_pt = requests.put(
            f"{BASE_URL}/port_tuples/{existing_pt_id}",
            json={"number": 444, "tcp_or_udp": "tcp"},
        )
        assert update_pt.status_code == 204

        delete_pt = requests.delete(f"{BASE_URL}/port_tuples/{existing_pt_id}")
        assert delete_pt.status_code == 200

        core_scope = requests.post(
            f"{BASE_URL}/scopes",
            json={"name": "core-scope"},
        )
        assert core_scope.status_code == 201
        core_scope_id = core_scope.json()["scope_id"]

        core_scope_list = requests.get(f"{BASE_URL}/scopes")
        assert core_scope_list.status_code == 200

        scope_item = requests.get(f"{BASE_URL}/scopes/{core_scope_id}")
        assert scope_item.status_code == 200

        update_scope = requests.put(
            f"{BASE_URL}/scopes/{core_scope_id}",
            json={"name": "core-scope-updated"},
        )
        assert update_scope.status_code == 204

        delete_scope = requests.delete(f"{BASE_URL}/scopes/{core_scope_id}")
        assert delete_scope.status_code == 200

        core_ut = requests.post(
            f"{BASE_URL}/user_types",
            json={
                "type_name": "CoreType",
                "function_name": "parse_core",
                "return_type": "uint",
            },
        )
        assert core_ut.status_code == 201
        core_ut_id = core_ut.json()["user_type_id"]

        core_ut_list = requests.get(f"{BASE_URL}/user_types")
        assert core_ut_list.status_code == 200

        core_ut_item = requests.get(f"{BASE_URL}/user_types/{core_ut_id}")
        assert core_ut_item.status_code == 200

        update_ut = requests.put(
            f"{BASE_URL}/user_types/{core_ut_id}",
            json={
                "type_name": "CoreType",
                "function_name": "parse_core",
                "return_type": "uint",
            },
        )
        assert update_ut.status_code == 204

        delete_ut = requests.delete(f"{BASE_URL}/user_types/{core_ut_id}")
        assert delete_ut.status_code == 200

        core_cp = requests.post(
            f"{BASE_URL}/copyright_entries",
            json={
                "copyright_holder_name": "Core Org",
                "copyright_contact_email": "core@example.com",
                "license": "Apache-2.0",
            },
        )
        assert core_cp.status_code == 201
        core_cp_id = core_cp.json()["copyright_id"]

        core_cp_list = requests.get(f"{BASE_URL}/copyright_entries")
        assert core_cp_list.status_code == 200
        assert any(entry["copyright_id"] == core_cp_id for entry in core_cp_list.json()["copyright_entries"])

        core_cp_item = requests.get(f"{BASE_URL}/copyright_entries/{core_cp_id}")
        assert core_cp_item.status_code == 200

        update_cp = requests.put(
            f"{BASE_URL}/copyright_entries/{core_cp_id}",
            json={
                "copyright_holder_name": "Core Org",
                "copyright_contact_email": "core@example.com",
                "license": "Apache-2.0",
            },
        )
        assert update_cp.status_code == 204

        delete_cp = requests.delete(f"{BASE_URL}/copyright_entries/{core_cp_id}")
        assert delete_cp.status_code == 200
        assert delete_cp.json()["impacted_configurations"] == []

        delete_assoc = requests.delete(f"{BASE_URL}/parsers/{parser_id}/configuration")
        assert delete_assoc.status_code == 204

        delete_config = requests.delete(f"{BASE_URL}/configurations/{configuration_id}")
        assert delete_config.status_code == 200

        delete_parser = requests.delete(f"{BASE_URL}/parsers/{parser_id}")
        assert delete_parser.status_code == 204
