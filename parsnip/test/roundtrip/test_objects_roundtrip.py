import requests
import pytest
import sys; import os; sys.path.append(os.path.dirname(os.path.dirname(__file__))); from parsnip.test.utils import TestData

from ..utils import BASE_URL


class TestObjectsRoundtrip:
    """Roundtrip tests for objects: POST -> GET -> export_data verification"""
    
    def test_object_roundtrip(self):
        """Test complete roundtrip for object: POST -> GET -> export_data verification"""
        # create object
        object_data = TestData.get_object_data()
        create_response = requests.post(f"{BASE_URL}/objects", json=object_data)
        assert create_response.status_code == 201
        
        created_object = create_response.json()
        assert "id" in created_object
        object_id = created_object["id"]
        
        # verify creation by getting the object back
        get_response = requests.get(f"{BASE_URL}/objects/{object_data['name']}")
        assert get_response.status_code == 200
        
        retrieved_object = get_response.json()
        assert retrieved_object["name"] == object_data["name"]
        assert retrieved_object["log_independently"] == object_data["log_independently"]
        assert retrieved_object["log_with_parent"] == object_data["log_with_parent"]
        
        # verify object appears in export_data
        export_response = requests.get(f"{BASE_URL}/export_data")
        assert export_response.status_code == 200
        
        exported_data = export_response.json()
        assert "objects" in exported_data
        # check if object exists in the objects list
        object_found = False
        for obj in exported_data["objects"]:
            if obj["name"] == object_data["name"]:
                object_found = True
                break
        assert object_found, f"Object {object_data['name']} not found in export_data"
        
        # cleanup - delete the object
        delete_response = requests.delete(f"{BASE_URL}/objects/{object_data['name']}")
        assert delete_response.status_code == 204
        
        # verify deletion
        get_deleted_response = requests.get(f"{BASE_URL}/objects/{object_data['name']}")
        assert get_deleted_response.status_code == 404