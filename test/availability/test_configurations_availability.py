import requests

from ..utils import BASE_URL, TestData, generate_unique_name

class TestConfigurationsAvailability:
    """Test basic availability of parser configuration endpoints"""

    def test_get_parser_configuration(self):
        """Test parser and top-level configuration endpoint availability."""
        parser_name = generate_unique_name("ConfigParser")
        create_parser = requests.post(f"{BASE_URL}/parsers", json={"parser_name": parser_name})
        assert create_parser.status_code == 201
        parser_id = create_parser.json()["parser_id"]

        config_data = TestData.get_configuration_data()
        create_config = requests.post(
            f"{BASE_URL}/parsers/{parser_id}/configuration",
            json=config_data,
        )
        assert create_config.status_code == 201
        configuration_id = create_config.json()["configuration_id"]

        response = requests.get(f"{BASE_URL}/parsers/{parser_id}/configuration")
        assert response.status_code == 200
        assert response.headers.get("Content-Type") == "application/json"
        data = response.json()
        assert data["configuration_id"] == configuration_id
        assert data["entry_point"] == config_data["entry_point"]

        list_response = requests.get(f"{BASE_URL}/configurations")
        assert list_response.status_code == 200
        assert "num_of_configurations" in list_response.json()
        assert any(
            config["configuration_id"] == configuration_id
            for config in list_response.json()["configurations"]
        )

        item_response = requests.get(f"{BASE_URL}/configurations/{configuration_id}")
        assert item_response.status_code == 200
        assert item_response.json()["configuration_id"] == configuration_id

        delete_assoc = requests.delete(f"{BASE_URL}/parsers/{parser_id}/configuration")
        assert delete_assoc.status_code == 204
        delete_config = requests.delete(f"{BASE_URL}/configurations/{configuration_id}")
        assert delete_config.status_code == 200
        delete_parser = requests.delete(f"{BASE_URL}/parsers/{parser_id}")
        assert delete_parser.status_code == 204
