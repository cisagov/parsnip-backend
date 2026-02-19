import requests
import pytest

from ..utils import BASE_URL

class TestSwitchesAvailability:
    """Test basic availability of switches API endpoint"""
    
    def test_get_switches(self):
        """Test GET /switches endpoint availability"""
        response = requests.get(f"{BASE_URL}/switches")
        assert response.status_code == 200
        assert response.headers.get("Content-Type") == "application/json"
        data = response.json()
        assert isinstance(data, dict)
        assert "number_of_switches" in data
        assert "switches" in data
        assert isinstance(data["switches"], list)

    def test_get_switch_options(self):
        """Test GET /switch_options endpoint availability"""
        response = requests.get(f"{BASE_URL}/switch_options")
        assert response.status_code == 200
        assert response.headers.get("Content-Type") == "application/json"
        data = response.json()
        assert isinstance(data, dict)
        assert "number_of_switch_options" in data
        assert "options" in data
        assert isinstance(data["options"], list)

    def test_get_switch_actions(self):
        """Test GET /switch_actions endpoint availability"""
        response = requests.get(f"{BASE_URL}/switch_actions")
        assert response.status_code == 200
        assert response.headers.get("Content-Type") == "application/json"
        data = response.json()
        assert isinstance(data, dict)
        assert "number_of_switch_action" in data
        assert "switch_action" in data
        assert isinstance(data["switch_action"], list)

    def test_get_dependencies(self):
        """Test GET /dependencies endpoint availability"""
        response = requests.get(f"{BASE_URL}/dependencies")
        assert response.status_code == 200
        assert response.headers.get("Content-Type") == "application/json"
        data = response.json()
        assert isinstance(data, dict)
        assert "number_of_dependencies" in data
        assert "dependencies" in data
        assert isinstance(data["dependencies"], list)
