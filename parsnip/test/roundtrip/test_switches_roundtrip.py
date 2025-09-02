import requests
import pytest
import sys; import os; sys.path.append(os.path.dirname(os.path.dirname(__file__))); from parsnip.test.utils import TestData

from ..utils import BASE_URL


class TestSwitchesRoundtrip:
    """Roundtrip tests for switches: POST -> GET -> export_data verification"""
    
    def test_switches_roundtrip(self):
        """Test switches roundtrip by first creating an object, then adding a switch"""
        # create an object first (required for switches)
        object_data = TestData.get_object_data()
        object_response = requests.post(f"{BASE_URL}/objects", json=object_data)
        assert object_response.status_code == 201
        
        object_id = object_response.json()["id"]
        
        # create a switch for this object
        switch_data = TestData.get_switch_data()
        switch_response = requests.post(f"{BASE_URL}/objects/{object_id}/switches", json=switch_data)
        assert switch_response.status_code == 201
        
        # verify switch by getting switches for this object
        get_switches_response = requests.get(f"{BASE_URL}/objects/{object_id}/switches")
        assert get_switches_response.status_code == 200
        
        object_switches = get_switches_response.json()
        assert isinstance(object_switches, list)
        assert len(object_switches) > 0
        
        # verify switch data
        created_switch = object_switches[0]
        assert created_switch["name"] == switch_data["name"]
        
        # verify switches appear in switches list
        switches_response = requests.get(f"{BASE_URL}/switches")
        assert switches_response.status_code == 200
        
        switches_list = switches_response.json()
        assert isinstance(switches_list, list)
        
        # verify export_data works
        export_response = requests.get(f"{BASE_URL}/export_data")
        assert export_response.status_code == 200
        
        # cleanup - delete the object (which should cascade delete the switch)
        delete_response = requests.delete(f"{BASE_URL}/objects/{object_data['name']}")
        assert delete_response.status_code == 204