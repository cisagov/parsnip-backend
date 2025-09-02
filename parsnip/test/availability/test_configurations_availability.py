import requests
import pytest

from ..utils import BASE_URL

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
        # Test with a dummy name (should auto-create)
        response = requests.get(f"{BASE_URL}/configurations/test_config")
        assert response.status_code == 200
        assert response.headers.get("Content-Type") == "application/json"
        data = response.json()
        assert data["parser_name"] == "test_config"