import requests
import pytest
import sys; import os; sys.path.append(os.path.dirname(os.path.dirname(__file__))); from parsnip.test.utils import TestData

from ..utils import BASE_URL


class TestEnumsRoundtrip:
    """Roundtrip tests for enums: POST -> GET -> export_data verification"""
    
    def test_enum_roundtrip(self):
        """Test complete roundtrip for enum: POST -> GET -> export_data verification"""
        # create enum
        enum_data = TestData.get_enum_data()
        create_response = requests.post(f"{BASE_URL}/enums", json=enum_data)
        assert create_response.status_code == 201
        
        created_enum = create_response.json()
        assert "id" in created_enum
        enum_id = created_enum["id"]
        
        # verify creation by getting the enum back
        get_response = requests.get(f"{BASE_URL}/enums/{enum_id}")
        assert get_response.status_code == 200
        
        retrieved_enum = get_response.json()
        assert retrieved_enum["name"] == enum_data["name"]
        assert retrieved_enum["size"] == enum_data["size"]
        assert retrieved_enum["reference"] == enum_data["reference"]
        assert retrieved_enum["note"] == enum_data["note"]
        
        # verify enum appears in export_data
        export_response = requests.get(f"{BASE_URL}/export_data")
        assert export_response.status_code == 200
        
        # parse exported data
        assert export_response.headers.get("Content-Type") == "application/json"
        exported_data = export_response.json()
        assert "enums" in exported_data
        assert enum_data["name"] in exported_data["enums"]
        
        # cleanup - delete the enum
        delete_response = requests.delete(f"{BASE_URL}/enums/{enum_id}")
        assert delete_response.status_code == 204
        
        # verify deletion
        get_deleted_response = requests.get(f"{BASE_URL}/enums/{enum_id}")
        assert get_deleted_response.status_code == 404