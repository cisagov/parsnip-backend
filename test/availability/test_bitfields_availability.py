import requests
import pytest

from ..utils import BASE_URL

class TestBitfieldsAvailability:
    """Test basic availability of bitfields API endpoint"""
    
    def test_get_bitfields(self):
        """Test GET /bitfields endpoint availability"""
        response = requests.get(f"{BASE_URL}/bitfields")
        assert response.status_code == 200
        assert response.headers.get("Content-Type") == "application/json"
        data = response.json()
        assert "num_bitfields" in data
        assert "bitfields" in data
        assert isinstance(data["bitfields"], list)
