import requests
import pytest

from ..utils import BASE_URL, TestData

class TestConfigurationsAvailability:
    """Test basic availability of configurations API endpoint"""

    def test_get_configurations(self):
        """Test GET /configurations endpoint availability"""
        response = requests.get(f"{BASE_URL}/configurations")
        assert response.status_code == 200
        assert response.headers.get("Content-Type") == "application/json"
        data = response.json()
        assert isinstance(data, list)

    def test_get_specific_configuration(self):
        """Test GET /configurations/{name} endpoint availability"""
        # Create a configuration first
        config_data = TestData.get_configuration_data()
        parser_name = config_data["parser_name"]

        # POST to create the configuration
        create_response = requests.post(f"{BASE_URL}/configurations", json=config_data)
        assert create_response.status_code == 201

        # Now GET the specific configuration
        response = requests.get(f"{BASE_URL}/configurations/{parser_name}")
        assert response.status_code == 200
        assert response.headers.get("Content-Type") == "application/json"
        data = response.json()
        assert data["parser_name"] == parser_name

        # Clean up - delete the configuration
        delete_response = requests.delete(f"{BASE_URL}/configurations/{parser_name}")
        assert delete_response.status_code == 204