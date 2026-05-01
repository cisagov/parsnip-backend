import requests
import pytest

from ..utils import BASE_URL, TestData


class TestDependenciesRoundtrip:
    """Roundtrip tests for dependencies and associations."""

    def test_dependencies_roundtrip(self):
        # create object
        object_data = TestData.get_object_data()
        object_response = requests.post(f"{BASE_URL}/objects", json=object_data)
        assert object_response.status_code == 201
        object_id = object_response.json()["object_id"]

        # create switch (unassociated)
        switch_data = TestData.get_switch_data()
        switch_response = requests.post(f"{BASE_URL}/switches", json=switch_data)
        assert switch_response.status_code == 201
        switch_id = switch_response.json()["switch_id"]

        # create dependency
        dependency_data = TestData.get_dependency_data()
        dep_response = requests.post(f"{BASE_URL}/dependencies", json=dependency_data)
        assert dep_response.status_code == 201
        dep_id = dep_response.json()["dependency_id"]

        # associate dependency with switch
        assoc_switch = requests.put(
            f"{BASE_URL}/switches/{switch_id}/dependencies",
            json={"dependency_id": dep_id},
        )
        assert assoc_switch.status_code == 204

        # associate dependency with object
        assoc_object = requests.put(
            f"{BASE_URL}/objects/{object_id}/dependencies",
            json={"dependency_id": dep_id},
        )
        assert assoc_object.status_code == 204

        # verify dependency details
        get_dep = requests.get(f"{BASE_URL}/dependencies/{dep_id}")
        assert get_dep.status_code == 200
        dep_payload = get_dep.json()
        assert dep_payload["name"] == dependency_data["name"]
        assert dep_payload["type"] == dependency_data["type"]

        # verify dependency appears for switch and object
        deps_for_switch = requests.get(f"{BASE_URL}/switches/{switch_id}/dependencies")
        assert deps_for_switch.status_code == 200
        assert any(dep["dependency_id"] == dep_id for dep in deps_for_switch.json()["dependencies"])

        deps_for_object = requests.get(f"{BASE_URL}/objects/{object_id}/dependencies")
        assert deps_for_object.status_code == 200
        assert any(dep["dependency_id"] == dep_id for dep in deps_for_object.json()["dependencies"])

        # disassociate from switch then re-associate
        disassoc_switch = requests.delete(
            f"{BASE_URL}/switches/{switch_id}/dependencies",
            json={"dependency_id": dep_id},
        )
        assert disassoc_switch.status_code == 204

        deps_for_switch = requests.get(f"{BASE_URL}/switches/{switch_id}/dependencies")
        assert deps_for_switch.status_code == 200
        assert all(dep["dependency_id"] != dep_id for dep in deps_for_switch.json()["dependencies"])

        assoc_switch = requests.put(
            f"{BASE_URL}/switches/{switch_id}/dependencies",
            json={"dependency_id": dep_id},
        )
        assert assoc_switch.status_code == 204

        # delete dependency and verify impacted lists
        delete_dep = requests.delete(f"{BASE_URL}/dependencies/{dep_id}")
        assert delete_dep.status_code == 200
        impacted = delete_dep.json()
        assert impacted["impacted_object_ids"] == [object_id]
        assert impacted["impacted_switch_ids"] == [switch_id]

        # cleanup
        requests.delete(f"{BASE_URL}/switches/{switch_id}")
        requests.delete(f"{BASE_URL}/objects/{object_id}")
