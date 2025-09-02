import requests
import pytest

from ..utils import BASE_URL

class TestExportAvailability:
    """Test basic availability of export_data API endpoint"""
    
    def test_get_export_data(self):
        """Test GET /export_data endpoint availability"""
        response = requests.get(f"{BASE_URL}/export_data")
        assert response.status_code == 200
        # Note: export_data returns a file, not JSON
        assert "application" in response.headers.get("Content-Type", "")
        assert response.content is not None
        assert len(response.content) > 0