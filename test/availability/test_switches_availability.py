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
        assert isinstance(data, list)