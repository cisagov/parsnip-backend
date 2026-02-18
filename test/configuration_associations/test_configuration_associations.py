import requests

from ..utils import BASE_URL, TestData


class TestConfigurationAssociations:
    def test_configuration_association_endpoints(self):
        # create configuration
        config_data = TestData.get_configuration_data()
        create_resp = requests.post(f"{BASE_URL}/configurations", json=config_data)
        assert create_resp.status_code == 201
        configuration_id = create_resp.json()["id"]

        # port tuple association
        port_tuple_payload = {"number": 80, "tcp_or_udp": "tcp"}
        add_pt = requests.post(
            f"{BASE_URL}/configuration/{configuration_id}/port_tuple",
            json=port_tuple_payload,
        )
        assert add_pt.status_code == 201

        get_pt = requests.get(f"{BASE_URL}/configuration/{configuration_id}/port_tuple")
        assert get_pt.status_code == 200
        pt_data = get_pt.json()
        assert pt_data["number_of_port_tuples"] >= 1
        assert any(pt["port"] == 80 for pt in pt_data["port_tuples"])

        # scope association
        add_scope = requests.post(
            f"{BASE_URL}/configuration/{configuration_id}/scope",
            json={"name": "test-scope"},
        )
        assert add_scope.status_code == 201

        get_scopes = requests.get(f"{BASE_URL}/configuration/{configuration_id}/scope")
        assert get_scopes.status_code == 200
        scope_data = get_scopes.json()
        assert scope_data["number_of_scopes"] >= 1
        assert any(scope["name"] == "test-scope" for scope in scope_data["scopes"])

        # user type association
        add_ut = requests.post(
            f"{BASE_URL}/configuration/{configuration_id}/user_types",
            json={
                "type_name": "TestType",
                "function_name": "parse_test",
                "return_type": "uint",
            },
        )
        assert add_ut.status_code == 201

        get_ut = requests.get(f"{BASE_URL}/configuration/{configuration_id}/user_types")
        assert get_ut.status_code == 200
        ut_data = get_ut.json()
        assert ut_data["number_of_user_types"] >= 1
        assert any(ut["type_name"] == "TestType" for ut in ut_data["user_types"])

        # copyright association
        add_cp = requests.post(
            f"{BASE_URL}/configuration/{configuration_id}/copyright",
            json={
                "copyright_holder_name": "Test Org",
                "copyright_contact_email": "test@example.com",
                "license": "MIT",
            },
        )
        assert add_cp.status_code == 201

        get_cp = requests.get(f"{BASE_URL}/configuration/{configuration_id}/copyright")
        assert get_cp.status_code == 200
        cp_data = get_cp.json()
        assert cp_data["number_of_copyright"] >= 1
        assert any(entry["license"] == "MIT" for entry in cp_data["copyright"])

        # core resource endpoints (POST + GET)
        core_pt = requests.post(
            f"{BASE_URL}/port_tuple",
            json={"number": 443, "tcp_or_udp": "tcp", "configuration_id": configuration_id},
        )
        assert core_pt.status_code == 201
        core_pt_list = requests.get(f"{BASE_URL}/port_tuple")
        assert core_pt_list.status_code == 200

        core_scope = requests.post(
            f"{BASE_URL}/scopes",
            json={"name": "core-scope", "configuration_id": configuration_id},
        )
        assert core_scope.status_code == 201
        core_scope_list = requests.get(f"{BASE_URL}/scopes")
        assert core_scope_list.status_code == 200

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
        core_ut_list = requests.get(f"{BASE_URL}/user_types")
        assert core_ut_list.status_code == 200

        core_cp = requests.post(
            f"{BASE_URL}/copyright",
            json={
                "copyright_holder_name": "Core Org",
                "copyright_contact_email": "core@example.com",
                "license": "Apache-2.0",
                "configuration_id": configuration_id,
            },
        )
        assert core_cp.status_code == 201
        core_cp_list = requests.get(f"{BASE_URL}/copyright")
        assert core_cp_list.status_code == 200

        # cleanup
        delete_config = requests.delete(f"{BASE_URL}/configurations/{config_data['parser_name']}")
        assert delete_config.status_code == 204
