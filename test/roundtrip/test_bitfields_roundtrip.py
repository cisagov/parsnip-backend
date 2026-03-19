import requests

from ..utils import BASE_URL, TestData, get_general_scope_id_global

class TestBitfieldsRoundtrip:
    """Roundtrip tests for bitfields: POST -> GET -> verify"""
    
    def test_bitfield_roundtrip(self):
        """Test complete roundtrip for bitfield: POST -> GET -> verify"""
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

        retrieved_bitfield = get_response.json()
        assert retrieved_bitfield["bitfield_name"] == bitfield_data["bitfield_name"]
        assert retrieved_bitfield["bitfield_size"] == bitfield_data["bitfield_size"]
        assert retrieved_bitfield["scope_id"] == get_general_scope_id_global()
        
        # cleanup - delete the bitfield
        delete_response = requests.delete(f"{BASE_URL}/bitfields/{bitfield_id}")
        assert delete_response.status_code == 200
        assert delete_response.json()["impacted_parser_names"] == []
        
        # verify deletion
        get_deleted_response = requests.get(f"{BASE_URL}/bitfields/{bitfield_id}")
        assert get_deleted_response.status_code == 404
