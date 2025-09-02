import requests
import pytest
import sys; import os; sys.path.append(os.path.dirname(os.path.dirname(__file__))); from parsnip.test.utils import TestData

from ..utils import BASE_URL

class TestBitfieldsRoundtrip:
    """Roundtrip tests for bitfields: POST -> GET -> export_data verification"""
    
    def test_bitfield_roundtrip(self):
        """Test complete roundtrip for bitfield: POST -> GET -> export_data verification"""
        # create bitfield
        bitfield_data = TestData.get_bitfield_data()
        create_response = requests.post(f"{BASE_URL}/bitfields", json=bitfield_data)
        assert create_response.status_code == 201
        
        created_bitfield = create_response.json()
        assert "id" in created_bitfield
        bitfield_id = created_bitfield["id"]
        
        # verify creation by getting the bitfield back
        get_response = requests.get(f"{BASE_URL}/bitfields/{bitfield_id}")
        assert get_response.status_code == 200
        
        retrieved_bitfield = get_response.json()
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
        assert delete_response.status_code == 204
        
        # verify deletion
        get_deleted_response = requests.get(f"{BASE_URL}/bitfields/{bitfield_id}")
        assert get_deleted_response.status_code == 404