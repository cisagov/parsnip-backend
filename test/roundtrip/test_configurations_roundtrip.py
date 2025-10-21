import requests
import pytest

from ..utils import BASE_URL, TestData


class TestConfigurationsRoundtrip:
    """Roundtrip tests for configurations: POST -> GET -> verify -> export_data"""
    
    def test_configuration_roundtrip(self):
        """Test complete roundtrip for configuration: POST -> GET -> verify -> export_data"""
        config_data = TestData.get_configuration_data()
        parser_name = config_data["parser_name"]

        # POST to create configuration
        create_response = requests.post(f"{BASE_URL}/configurations", json=config_data)
        assert create_response.status_code == 201

        # GET the configuration to verify it was created
        get_response = requests.get(f"{BASE_URL}/configurations/{parser_name}")
        assert get_response.status_code == 200

        retrieved_config = get_response.json()
        assert retrieved_config["parser_name"] == parser_name
        assert "entry_point" in retrieved_config
        assert "uses_tcp_ip" in retrieved_config

        # verify configuration appears in configurations list
        list_response = requests.get(f"{BASE_URL}/configurations")
        assert list_response.status_code == 200

        configurations = list_response.json()
        config_found = False
        for config in configurations:
            if config["parser_name"] == parser_name:
                config_found = True
                break
        assert config_found, f"Configuration {parser_name} not found in configurations list"

        # verify export_data works (configurations may not appear in export_data structure)
        export_response = requests.get(f"{BASE_URL}/export_data")
        assert export_response.status_code == 200

        # Clean up - delete the configuration
        delete_response = requests.delete(f"{BASE_URL}/configurations/{parser_name}")
        assert delete_response.status_code == 204