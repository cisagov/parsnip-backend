import requests
import pytest

from ..utils import BASE_URL

class TestObjectsAvailability:
    """Test basic availability of objects API endpoint"""
    
    def test_get_objects(self):
        """Test GET /objects endpoint availability"""
        response = requests.get(f"{BASE_URL}/objects")
        assert response.status_code == 200
        assert response.headers.get("Content-Type") == "application/json"
        data = response.json()
        assert "number_of_objects" in data
        assert "objects" in data
        assert isinstance(data["objects"], list)
