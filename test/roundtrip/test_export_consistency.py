import requests
import pytest

from ..utils import BASE_URL, TestData


class TestExportConsistency:
    """Test that export_data contains all created items across blueprints"""
    
    def test_export_data_consistency(self):
        """Test that export_data contains all created items across blueprints"""
        created_items = {}
        
        # create one of each type
        enum_data = TestData.get_enum_data()
        enum_response = requests.post(f"{BASE_URL}/enums", json=enum_data)
        assert enum_response.status_code == 201
        created_items["enum"] = {"id": enum_response.json()["enum_id"], "name": enum_data["enum_name"]}
        
        bitfield_data = TestData.get_bitfield_data()
        bitfield_response = requests.post(f"{BASE_URL}/bitfields", json=bitfield_data)
        assert bitfield_response.status_code == 201
        created_items["bitfield"] = {"id": bitfield_response.json()["bitfield_id"], "name": bitfield_data["bitfield_name"]}
        
        object_data = TestData.get_object_data()
        object_response = requests.post(f"{BASE_URL}/objects", json=object_data)
        assert object_response.status_code == 201
        created_items["object"] = {"id": object_response.json()["object_id"], "name": object_data["object_name"]}
        
        # get export data
        export_response = requests.get(f"{BASE_URL}/export_data")
        assert export_response.status_code == 200
        exported_data = export_response.json()
        
        # verify all created items appear in export
        assert created_items["enum"]["name"] in exported_data["enums"]
        assert created_items["bitfield"]["name"] in exported_data["bitfields"]
        
        # check object appears in objects list
        object_found = False
        for obj in exported_data["objects"]:
            if obj["name"] == created_items["object"]["name"]:
                object_found = True
                break
        assert object_found
        
        # cleanup
        requests.delete(f"{BASE_URL}/enums/{created_items['enum']['id']}")
        requests.delete(f"{BASE_URL}/bitfields/{created_items['bitfield']['id']}")
        requests.delete(f"{BASE_URL}/objects/{created_items['object']['id']}")
