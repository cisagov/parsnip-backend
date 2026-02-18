import requests
import pytest

from ..utils import BASE_URL

class TestEnumsAvailability:
    """Test basic availability of enums API endpoint"""
    
    def test_get_enums(self):
        """Test GET /enums endpoint availability"""
        response = requests.get(f"{BASE_URL}/enums")
        assert response.status_code == 200
        assert response.headers.get("Content-Type") == "application/json"
        data = response.json()
        assert isinstance(data, dict)
        assert "number_of_enums" in data
        assert "enums" in data
        assert isinstance(data["enums"], list)
