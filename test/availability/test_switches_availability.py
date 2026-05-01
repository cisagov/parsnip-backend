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
        assert "num_switches" in data
        assert "switches" in data
        assert isinstance(data["switches"], list)

    def test_get_switch_options(self):
        """Test GET /switch_options endpoint availability"""
        response = requests.get(f"{BASE_URL}/switch_options")
        assert response.status_code == 200
        assert response.headers.get("Content-Type") == "application/json"
        data = response.json()
        assert isinstance(data, dict)
        assert "num_switch_options" in data
        assert "switch_options" in data
        assert isinstance(data["switch_options"], list)

    def test_get_switch_actions(self):
        """Test GET /switch_actions endpoint availability"""
        response = requests.get(f"{BASE_URL}/switch_actions")
        assert response.status_code == 200
        assert response.headers.get("Content-Type") == "application/json"
        data = response.json()
        assert isinstance(data, dict)
        assert "num_switch_actions" in data
        assert "switch_actions" in data
        assert isinstance(data["switch_actions"], list)

    def test_get_dependencies(self):
        """Test GET /dependencies endpoint availability"""
        response = requests.get(f"{BASE_URL}/dependencies")
        assert response.status_code == 200
        assert response.headers.get("Content-Type") == "application/json"
        data = response.json()
        assert isinstance(data, dict)
        assert "num_dependencies" in data
        assert "dependencies" in data
        assert isinstance(data["dependencies"], list)
