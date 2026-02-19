import requests
import pytest

from ..utils import BASE_URL, TestData

class TestBitfieldsRoundtrip:
    """Roundtrip tests for bitfields: POST -> GET -> export_data verification"""
    
    def test_bitfield_roundtrip(self):
        """Test complete roundtrip for bitfield: POST -> GET -> export_data verification"""
        # create bitfield
        bitfield_data = TestData.get_bitfield_data()
        create_response = requests.post(f"{BASE_URL}/bitfields", json=bitfield_data)
        assert create_response.status_code == 201
        
        created_bitfield = create_response.json()
        assert "bitfield_id" in created_bitfield
        bitfield_id = created_bitfield["bitfield_id"]
        
        # verify creation by getting the bitfield back
        get_response = requests.get(f"{BASE_URL}/bitfields/{bitfield_id}")
        assert get_response.status_code == 200
        
        payload = get_response.json()
        assert payload["num_bitfields"] == 1
        retrieved_bitfield = payload["bitfields"][0]
        assert retrieved_bitfield["bitfield_name"] == bitfield_data["bitfield_name"]
        assert retrieved_bitfield["bitfield_size"] == bitfield_data["bitfield_size"]
        
        # verify bitfield appears in export_data
        export_response = requests.get(f"{BASE_URL}/export_data")
        assert export_response.status_code == 200
        
        exported_data = export_response.json()
        assert "bitfields" in exported_data
        assert bitfield_data["bitfield_name"] in exported_data["bitfields"]
        
        # cleanup - delete the bitfield
        delete_response = requests.delete(f"{BASE_URL}/bitfields/{bitfield_id}")
        assert delete_response.status_code == 200
        assert delete_response.json()["impacted_parsers"] == []
        
        # verify deletion
        get_deleted_response = requests.get(f"{BASE_URL}/bitfields/{bitfield_id}")
        assert get_deleted_response.status_code == 404
