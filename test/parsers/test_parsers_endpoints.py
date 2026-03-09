import requests

from ..utils import BASE_URL, TestData, generate_unique_name


class TestParsersEndpoints:
    def test_create_parser_with_name_url_route(self):
        parser_name = generate_unique_name("ParserByPath")

        create_resp = requests.post(f"{BASE_URL}/parsers/{parser_name}", json={})
        assert create_resp.status_code == 201
        parser_id = create_resp.json()["parser_id"]

        get_resp = requests.get(f"{BASE_URL}/parsers/{parser_name}")
        assert get_resp.status_code == 200
        assert get_resp.json()["parser_id"] == parser_id
        assert get_resp.json()["parser_name"] == parser_name

        mismatch_resp = requests.post(
            f"{BASE_URL}/parsers/{parser_name}",
            json={"parser_name": generate_unique_name("DifferentParser")},
        )
        assert mismatch_resp.status_code == 400

        delete_resp = requests.delete(f"{BASE_URL}/parsers/{parser_name}")
        assert delete_resp.status_code == 204

    def test_parser_crud_and_configuration_link(self):
        parser_name = generate_unique_name("TestParser")

        # create parser
        create_resp = requests.post(f"{BASE_URL}/parsers", json={"parser_name": parser_name})
        assert create_resp.status_code == 201
        parser_id = create_resp.json()["parser_id"]

        # list parsers
        list_resp = requests.get(f"{BASE_URL}/parsers")
        assert list_resp.status_code == 200
        payload = list_resp.json()
        assert "num_parsers" in payload
        assert "parsers" in payload
        assert any(p["parser_name"] == parser_name for p in payload["parsers"])

        # get parser
        get_resp = requests.get(f"{BASE_URL}/parsers/{parser_name}")
        assert get_resp.status_code == 200
        parser_data = get_resp.json()
        assert parser_data["parser_name"] == parser_name
        assert parser_data["configuration_id"] is None
        assert parser_data["parser_id"] == parser_id

        # create configuration via parser endpoint
        config_data = TestData.get_configuration_data()
        config_resp = requests.post(
            f"{BASE_URL}/parsers/{parser_name}/configuration",
            json=config_data,
        )
        assert config_resp.status_code == 201
        config_id = config_resp.json()["configuration_id"]

        # update parser with configuration (no-op but should succeed)
        update_resp = requests.put(
            f"{BASE_URL}/parsers/{parser_name}",
            json={"configuration_id": config_id},
        )
        assert update_resp.status_code == 200
        assert update_resp.json()["parser_id"] == parser_id

        # get parser configuration via endpoint
        cfg_resp = requests.get(f"{BASE_URL}/parsers/{parser_name}/configuration")
        assert cfg_resp.status_code == 200
        cfg_payload = cfg_resp.json()
        assert cfg_payload["entry_point"] == config_data["entry_point"]
        assert cfg_payload["uses_tcp"] == config_data["uses_tcp"]

        # cleanup
        delete_config = requests.delete(f"{BASE_URL}/parsers/{parser_name}/configuration")
        assert delete_config.status_code == 204
        delete_parser = requests.delete(f"{BASE_URL}/parsers/{parser_name}")
        assert delete_parser.status_code == 204

    def test_create_configuration_via_parser(self):
        parser_name = generate_unique_name("ParserConfig")

        create_parser = requests.post(f"{BASE_URL}/parsers", json={"parser_name": parser_name})
        assert create_parser.status_code == 201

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
            f"{BASE_URL}/parsers/{parser_name}/configuration",
            json=config_payload,
        )
        assert create_cfg.status_code == 201
        assert "configuration_id" in create_cfg.json()

        get_cfg = requests.get(f"{BASE_URL}/parsers/{parser_name}/configuration")
        assert get_cfg.status_code == 200
        cfg_payload = get_cfg.json()
        assert cfg_payload["entry_point"] == config_payload["entry_point"]
        assert cfg_payload["uses_tcp"] == config_payload["uses_tcp"]
        assert cfg_payload["uses_udp"] == config_payload["uses_udp"]

        # cleanup
        delete_config = requests.delete(f"{BASE_URL}/parsers/{parser_name}/configuration")
        assert delete_config.status_code == 204
        delete_parser = requests.delete(f"{BASE_URL}/parsers/{parser_name}")
        assert delete_parser.status_code == 204
