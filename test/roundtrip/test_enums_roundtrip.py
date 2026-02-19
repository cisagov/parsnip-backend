import requests
import pytest

from ..utils import BASE_URL, TestData


class TestEnumsRoundtrip:
    """Roundtrip tests for enums: POST -> GET -> export_data verification"""
    
    def test_enum_roundtrip(self):
        """Test complete roundtrip for enum: POST -> GET -> export_data verification"""
        # create enum
        enum_data = TestData.get_enum_data()
        create_response = requests.post(f"{BASE_URL}/enums", json=enum_data)
        assert create_response.status_code == 201
        
        created_enum = create_response.json()
        assert "enum_id" in created_enum
        enum_id = created_enum["enum_id"]
        
        # verify creation by getting the enum back
        get_response = requests.get(f"{BASE_URL}/enums/{enum_id}")
        assert get_response.status_code == 200
        
        retrieved_enum = get_response.json()
        assert retrieved_enum["enum_name"] == enum_data["enum_name"]
        assert retrieved_enum["enum_size"] == enum_data["enum_size"]
        assert retrieved_enum["enum_reference"] == enum_data["enum_reference"]
        assert retrieved_enum["enun_notes"] == enum_data["enum_notes"]
        assert retrieved_enum["enum_endianness"] == enum_data["enum_endianness"]
        
        # verify enum appears in export_data
        export_response = requests.get(f"{BASE_URL}/export_data")
        assert export_response.status_code == 200
        
        # parse exported data
        assert export_response.headers.get("Content-Type") == "application/json"
        exported_data = export_response.json()
        assert "enums" in exported_data
        assert enum_data["enum_name"] in exported_data["enums"]
        
        # cleanup - delete the enum
        delete_response = requests.delete(f"{BASE_URL}/enums/{enum_id}")
        assert delete_response.status_code == 200
        
        # verify deletion
        get_deleted_response = requests.get(f"{BASE_URL}/enums/{enum_id}")
        assert get_deleted_response.status_code == 404
