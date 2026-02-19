import requests

from ..utils import BASE_URL, TestData, generate_unique_name


class TestConfigurationsRoundtrip:
    """Roundtrip tests for parser configurations: POST -> GET -> verify"""
    
    def test_configuration_roundtrip(self):
        """Test complete roundtrip for configuration: POST -> GET -> verify"""
        parser_name = generate_unique_name("ConfigParser")
        create_parser = requests.post(f"{BASE_URL}/parsers", json={"parser_name": parser_name})
        assert create_parser.status_code == 201

        config_data = TestData.get_configuration_data()

        # POST to create configuration
        create_response = requests.post(
            f"{BASE_URL}/parsers/{parser_name}/configuration",
            json=config_data,
        )
        assert create_response.status_code == 201

        # GET the configuration to verify it was created
        get_response = requests.get(f"{BASE_URL}/parsers/{parser_name}/configuration")
        assert get_response.status_code == 200

        retrieved_config = get_response.json()
        assert retrieved_config["entry_point"] == config_data["entry_point"]
        assert "uses_tcp" in retrieved_config

        # Clean up - delete the configuration and parser
        delete_response = requests.delete(f"{BASE_URL}/parsers/{parser_name}/configuration")
        assert delete_response.status_code == 204
        delete_parser = requests.delete(f"{BASE_URL}/parsers/{parser_name}")
        assert delete_parser.status_code == 204
