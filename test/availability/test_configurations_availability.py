import requests

from ..utils import BASE_URL, TestData, generate_unique_name

class TestConfigurationsAvailability:
    """Test basic availability of parser configuration endpoints"""

    def test_get_parser_configuration(self):
        """Test GET /parsers/{parser_name}/configuration endpoint availability"""
        parser_name = generate_unique_name("ConfigParser")
        create_parser = requests.post(f"{BASE_URL}/parsers", json={"parser_name": parser_name})
        assert create_parser.status_code == 201

        config_data = TestData.get_configuration_data()
        create_config = requests.post(
            f"{BASE_URL}/parsers/{parser_name}/configuration",
            json=config_data,
        )
        assert create_config.status_code == 201

        response = requests.get(f"{BASE_URL}/parsers/{parser_name}/configuration")
        assert response.status_code == 200
        assert response.headers.get("Content-Type") == "application/json"
        data = response.json()
        assert data["entry_point"] == config_data["entry_point"]

        delete_config = requests.delete(f"{BASE_URL}/parsers/{parser_name}/configuration")
        assert delete_config.status_code == 204
        delete_parser = requests.delete(f"{BASE_URL}/parsers/{parser_name}")
        assert delete_parser.status_code == 204
