import requests

from ..utils import BASE_URL, TestData


class TestEnumsRoundtrip:
    """Roundtrip tests for enums: POST -> GET -> verify"""
    
    def test_enum_roundtrip(self):
        """Test complete roundtrip for enum: POST -> GET -> verify"""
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
        assert retrieved_enum["enum_notes"] == enum_data["enum_notes"]
        assert retrieved_enum["enum_endianness"] == enum_data["enum_endianness"]
        assert retrieved_enum["scope_id"] == enum_data["scope_id"]
        
        # cleanup - delete the enum
        delete_response = requests.delete(f"{BASE_URL}/enums/{enum_id}")
        assert delete_response.status_code == 200
        
        # verify deletion
        get_deleted_response = requests.get(f"{BASE_URL}/enums/{enum_id}")
        assert get_deleted_response.status_code == 404
