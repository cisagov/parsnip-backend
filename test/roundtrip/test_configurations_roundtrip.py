import requests

from ..utils import BASE_URL, TestData, generate_unique_name


class TestConfigurationsRoundtrip:
    """Roundtrip tests for parser configurations: POST -> GET -> verify"""
    
    def test_configuration_roundtrip(self):
        """Test complete roundtrip for configuration: POST -> GET -> verify"""
        parser_name = generate_unique_name("ConfigParser")
        create_parser = requests.post(f"{BASE_URL}/parsers", json={"parser_name": parser_name})
        assert create_parser.status_code == 201
        parser_id = create_parser.json()["parser_id"]

        config_data = TestData.get_configuration_data()

        # POST to create configuration
        create_response = requests.post(
            f"{BASE_URL}/parsers/{parser_id}/configuration",
            json=config_data,
        )
        assert create_response.status_code == 201
        configuration_id = create_response.json()["configuration_id"]

        # GET the configuration to verify it was created
        get_response = requests.get(f"{BASE_URL}/parsers/{parser_id}/configuration")
        assert get_response.status_code == 200

        retrieved_config = get_response.json()
        assert retrieved_config["configuration_id"] == configuration_id
        assert retrieved_config["entry_point"] == config_data["entry_point"]
        assert "uses_tcp" in retrieved_config

        update_response = requests.put(
            f"{BASE_URL}/configurations/{configuration_id}",
            json={"short_description": "Updated description"},
        )
        assert update_response.status_code == 200

        get_updated = requests.get(f"{BASE_URL}/configurations/{configuration_id}")
        assert get_updated.status_code == 200
        assert get_updated.json()["short_description"] == "Updated description"

        delete_assoc = requests.delete(f"{BASE_URL}/parsers/{parser_id}/configuration")
        assert delete_assoc.status_code == 204

        delete_response = requests.delete(f"{BASE_URL}/configurations/{configuration_id}")
        assert delete_response.status_code == 200
        delete_parser = requests.delete(f"{BASE_URL}/parsers/{parser_id}")
        assert delete_parser.status_code == 204
