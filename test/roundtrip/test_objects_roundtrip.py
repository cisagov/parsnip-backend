import requests

from ..utils import BASE_URL, TestData, get_general_scope_id_global


class TestObjectsRoundtrip:
    """Roundtrip tests for objects: POST -> GET -> verify"""
    
    def test_object_roundtrip(self):
        """Test complete roundtrip for object: POST -> GET -> verify"""
        # create object
        object_data = TestData.get_object_data()
        create_response = requests.post(f"{BASE_URL}/objects", json=object_data)
        assert create_response.status_code == 201
        
        created_object = create_response.json()
        assert "object_id" in created_object
        object_id = created_object["object_id"]
        
        # verify creation by getting the object back
        get_response = requests.get(f"{BASE_URL}/objects/{object_id}")
        assert get_response.status_code == 200
        
        retrieved_object = get_response.json()
        assert retrieved_object["object_name"] == object_data["object_name"]
        assert retrieved_object["log_independently"] == object_data["log_independently"]
        assert retrieved_object["log_with_parent"] == object_data["log_with_parent"]
        assert retrieved_object["scope_id"] == get_general_scope_id_global()
        
        # cleanup - delete the object
        delete_response = requests.delete(f"{BASE_URL}/objects/{object_id}")
        assert delete_response.status_code == 200
        assert delete_response.json()["impacted_parser_names"] == []
        
        # verify deletion
        get_deleted_response = requests.get(f"{BASE_URL}/objects/{object_id}")
        assert get_deleted_response.status_code == 404
