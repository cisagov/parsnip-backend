import requests

from ..utils import BASE_URL, TestData, generate_unique_name


class TestConfigurationAssociations:
    def test_configuration_association_endpoints(self):
        # create parser + configuration
        parser_name = generate_unique_name("ConfigAssocParser")
        create_parser = requests.post(f"{BASE_URL}/parsers", json={"parser_name": parser_name})
        assert create_parser.status_code == 201

        config_data = TestData.get_configuration_data()
        create_resp = requests.post(
            f"{BASE_URL}/parsers/{parser_name}/configuration",
            json=config_data,
        )
        assert create_resp.status_code == 201
        configuration_id = create_resp.json()["configuration_id"]

        # port tuple association
        port_tuple_payload = {"number": 80, "tcp_or_udp": "tcp"}
        add_pt = requests.post(
            f"{BASE_URL}/configurations/{configuration_id}/port_tuples",
            json=port_tuple_payload,
        )
        assert add_pt.status_code == 201
        port_tuple_id = add_pt.json()["port_tuple_id"]

        get_pt = requests.get(f"{BASE_URL}/configurations/{configuration_id}/port_tuples")
        assert get_pt.status_code == 200
        pt_data = get_pt.json()
        assert pt_data["num_port_tuples"] >= 1
        assert any(pt["number"] == 80 for pt in pt_data["port_tuples"])

        # associate existing port tuple via PUT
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

        # disassociate port tuple
        disassoc_pt = requests.delete(
            f"{BASE_URL}/configurations/{configuration_id}/port_tuples",
            json={"port_tuple_id": port_tuple_id},
        )
        assert disassoc_pt.status_code == 204
        get_pt_after = requests.get(f"{BASE_URL}/configurations/{configuration_id}/port_tuples")
        assert get_pt_after.status_code == 200
        assert all(
            pt["port_tuple_id"] != port_tuple_id for pt in get_pt_after.json()["port_tuples"]
        )

        # scope association
        add_scope = requests.post(
            f"{BASE_URL}/configurations/{configuration_id}/scopes",
            json={"name": "test-scope"},
        )
        assert add_scope.status_code == 201
        scope_id = add_scope.json()["scope_id"]

        get_scopes = requests.get(f"{BASE_URL}/configurations/{configuration_id}/scopes")
        assert get_scopes.status_code == 200
        scope_data = get_scopes.json()
        assert scope_data["num_scopes"] >= 1
        assert any(scope["name"] == "test-scope" for scope in scope_data["scopes"])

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
        get_scopes_after = requests.get(f"{BASE_URL}/configurations/{configuration_id}/scopes")
        assert get_scopes_after.status_code == 200
        assert all(
            scope["scope_id"] != scope_id for scope in get_scopes_after.json()["scopes"]
        )

        # user type association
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
        ut_data = get_ut.json()
        assert ut_data["num_user_types"] >= 1
        assert any(ut["type_name"] == "TestType" for ut in ut_data["user_types"])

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
        get_ut_after = requests.get(f"{BASE_URL}/configurations/{configuration_id}/user_types")
        assert get_ut_after.status_code == 200
        assert all(
            ut["user_type_id"] != user_type_id for ut in get_ut_after.json()["user_types"]
        )

        # copyright association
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
        cp_data = get_cp.json()
        assert cp_data["num_copyright_entries"] == 1
        assert cp_data["copyright_entries"][0]["license"] == "MIT"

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
        get_cp_after = requests.get(f"{BASE_URL}/configurations/{configuration_id}/copyright_entries")
        assert get_cp_after.status_code == 200
        assert get_cp_after.json()["num_copyright_entries"] == 0

        # core resource endpoints (POST + GET)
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
            json={"name": "core-scope", "configuration_id": configuration_id},
        )
        assert core_scope.status_code == 201
        scope_id = core_scope.json()["scope_id"]
        core_scope_list = requests.get(f"{BASE_URL}/scopes")
        assert core_scope_list.status_code == 200
        scope_item = requests.get(f"{BASE_URL}/scopes/{scope_id}")
        assert scope_item.status_code == 200
        update_scope = requests.put(f"{BASE_URL}/scopes/{scope_id}", json={"name": "core-scope-updated"})
        assert update_scope.status_code == 204
        delete_scope = requests.delete(f"{BASE_URL}/scopes/{scope_id}")
        assert delete_scope.status_code == 200

        core_ut = requests.post(
            f"{BASE_URL}/user_types",
            json={
                "type_name": "CoreType",
                "function_name": "parse_core",
                "return_type": "uint",
                "configuration_id": configuration_id,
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
            json={"type_name": "CoreType", "function_name": "parse_core", "return_type": "uint"},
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
                "configuration_id": configuration_id,
            },
        )
        assert core_cp.status_code == 201
        core_cp_id = core_cp.json()["copyright_id"]
        core_cp_list = requests.get(f"{BASE_URL}/copyright_entries")
        assert core_cp_list.status_code == 200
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

        # cleanup
        delete_config = requests.delete(f"{BASE_URL}/parsers/{parser_name}/configuration")
        assert delete_config.status_code == 204
        delete_parser = requests.delete(f"{BASE_URL}/parsers/{parser_name}")
        assert delete_parser.status_code == 204
