import requests

from ..utils import BASE_URL, TestData, generate_unique_name


class TestParsersEndpoints:
    def test_parser_path_post_is_not_supported(self):
        response = requests.post(f"{BASE_URL}/parsers/1", json={})
        assert response.status_code == 405

    def test_parser_update_requires_parser_name_even_for_association_updates(self):
        parser_name = generate_unique_name("RequireParserName")
        create_resp = requests.post(f"{BASE_URL}/parsers", json={"parser_name": parser_name})
        assert create_resp.status_code == 201
        parser_id = create_resp.json()["parser_id"]

        missing_name = requests.put(
            f"{BASE_URL}/parsers/{parser_id}",
            json={"switch_ids": []},
        )
        assert missing_name.status_code == 400
        assert missing_name.json()["error"] == "parser_name is required"

        delete_parser = requests.delete(f"{BASE_URL}/parsers/{parser_id}")
        assert delete_parser.status_code == 204

    def test_parser_crud_and_configuration_link(self):
        parser_name = generate_unique_name("TestParser")

        create_resp = requests.post(f"{BASE_URL}/parsers", json={"parser_name": parser_name})
        assert create_resp.status_code == 201
        parser_id = create_resp.json()["parser_id"]

        list_resp = requests.get(f"{BASE_URL}/parsers")
        assert list_resp.status_code == 200
        payload = list_resp.json()
        assert payload["num_parsers"] >= 1
        assert any(parser["parser_id"] == parser_id for parser in payload["parsers"])

        get_resp = requests.get(f"{BASE_URL}/parsers/{parser_id}")
        assert get_resp.status_code == 200
        parser_data = get_resp.json()
        assert parser_data["parser_name"] == parser_name
        assert parser_data["configuration_id"] is None
        assert parser_data["parser_id"] == parser_id

        config_data = TestData.get_configuration_data()
        config_resp = requests.post(
            f"{BASE_URL}/parsers/{parser_id}/configuration",
            json=config_data,
        )
        assert config_resp.status_code == 201
        config_id = config_resp.json()["configuration_id"]

        cfg_resp = requests.get(f"{BASE_URL}/parsers/{parser_id}/configuration")
        assert cfg_resp.status_code == 200
        cfg_payload = cfg_resp.json()
        assert cfg_payload["configuration_id"] == config_id
        assert cfg_payload["entry_point"] == config_data["entry_point"]

        delete_assoc = requests.delete(f"{BASE_URL}/parsers/{parser_id}/configuration")
        assert delete_assoc.status_code == 204

        missing_cfg = requests.get(f"{BASE_URL}/parsers/{parser_id}/configuration")
        assert missing_cfg.status_code == 404

        standalone_config = requests.post(
            f"{BASE_URL}/configurations",
            json=TestData.get_configuration_data(),
        )
        assert standalone_config.status_code == 201
        standalone_config_id = standalone_config.json()["configuration_id"]

        associate_resp = requests.put(
            f"{BASE_URL}/parsers/{parser_id}/configuration",
            json={"configuration_id": standalone_config_id},
        )
        assert associate_resp.status_code == 204

        updated_name = generate_unique_name("UpdatedParser")
        update_resp = requests.put(
            f"{BASE_URL}/parsers/{parser_id}",
            json={"parser_name": updated_name},
        )
        assert update_resp.status_code == 200
        assert update_resp.json()["parser_id"] == parser_id

        get_updated = requests.get(f"{BASE_URL}/parsers/{parser_id}")
        assert get_updated.status_code == 200
        assert get_updated.json()["parser_name"] == updated_name
        assert get_updated.json()["configuration_id"] == standalone_config_id

        delete_second_assoc = requests.delete(f"{BASE_URL}/parsers/{parser_id}/configuration")
        assert delete_second_assoc.status_code == 204

        delete_first_config = requests.delete(f"{BASE_URL}/configurations/{config_id}")
        assert delete_first_config.status_code == 200

        delete_second_config = requests.delete(f"{BASE_URL}/configurations/{standalone_config_id}")
        assert delete_second_config.status_code == 200

        delete_parser = requests.delete(f"{BASE_URL}/parsers/{parser_id}")
        assert delete_parser.status_code == 204

    def test_create_configuration_via_parser(self):
        parser_name = generate_unique_name("ParserConfig")

        create_parser = requests.post(f"{BASE_URL}/parsers", json={"parser_name": parser_name})
        assert create_parser.status_code == 201
        parser_id = create_parser.json()["parser_id"]

        config_payload = {
            "entry_point": "test_entry",
            "uses_tcp": True,
            "uses_layer_2": False,
            "uses_udp": False,
            "version": "1.0.0",
            "short_description": "Parser config",
            "long_description": "Parser configuration via parser",
        }

        create_cfg = requests.post(
            f"{BASE_URL}/parsers/{parser_id}/configuration",
            json=config_payload,
        )
        assert create_cfg.status_code == 201
        configuration_id = create_cfg.json()["configuration_id"]

        get_cfg = requests.get(f"{BASE_URL}/parsers/{parser_id}/configuration")
        assert get_cfg.status_code == 200
        cfg_payload = get_cfg.json()
        assert cfg_payload["configuration_id"] == configuration_id
        assert cfg_payload["entry_point"] == config_payload["entry_point"]
        assert cfg_payload["uses_tcp"] == config_payload["uses_tcp"]
        assert cfg_payload["uses_udp"] == config_payload["uses_udp"]

        delete_assoc = requests.delete(f"{BASE_URL}/parsers/{parser_id}/configuration")
        assert delete_assoc.status_code == 204

        delete_cfg = requests.delete(f"{BASE_URL}/configurations/{configuration_id}")
        assert delete_cfg.status_code == 200

        delete_parser = requests.delete(f"{BASE_URL}/parsers/{parser_id}")
        assert delete_parser.status_code == 204
