import requests
import pytest
import sys; import os; sys.path.append(os.path.dirname(os.path.dirname(__file__))); from parsnip.test.utils import TestData

from ..utils import BASE_URL


class TestConfigurationsRoundtrip:
    """Roundtrip tests for configurations: GET (auto-create) -> verify -> export_data"""
    
    def test_configuration_roundtrip(self):
        """Test complete roundtrip for configuration: GET (auto-create) -> verify -> export_data"""
        # configuration endpoint auto-creates configurations when accessed
        config_data = TestData.get_configuration_data()
        parser_name = config_data["parser_name"]
        
        # access configuration (this auto-creates it)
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
        
        # Note: We don't delete configurations as there may not be a delete endpoint