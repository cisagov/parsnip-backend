import requests
import pytest

from ..utils import (
    BASE_URL,
    TestData,
    generate_unique_name,
    get_general_scope_id_global,
)


class TestSwitchesRoundtrip:
    """Roundtrip tests for switches: POST -> GET verification"""

    def test_switches_roundtrip(self):
        """Test switches roundtrip with actions and options."""
        # create parser
        parser_name = generate_unique_name("SwitchParser")
        parser_response = requests.post(f"{BASE_URL}/parsers", json={"parser_name": parser_name})
        assert parser_response.status_code == 201
        parser_id = parser_response.json()["parser_id"]

        # create switch action
        action_data = TestData.get_switch_action_data()
        action_response = requests.post(f"{BASE_URL}/switch_actions", json=action_data)
        assert action_response.status_code == 201
        action_id = action_response.json()["switch_action_id"]

        # create switch option (unassociated)
        option_data = TestData.get_switch_option_data(action_id)
        option_response = requests.post(f"{BASE_URL}/switch_options", json=option_data)
        assert option_response.status_code == 201
        option_id = option_response.json()["switch_option_id"]

        # create switch associated with parser and option
        switch_data = TestData.get_switch_data()
        switch_data["switch_option_ids"] = [option_id]
        switch_response = requests.post(
            f"{BASE_URL}/parsers/{parser_id}/switches",
            json=switch_data,
        )
        assert switch_response.status_code == 201
        switch_id = switch_response.json()["switch_id"]

        # verify switch by getting switches for this parser
        get_switches_response = requests.get(f"{BASE_URL}/parsers/{parser_id}/switches")
        assert get_switches_response.status_code == 200
        switches_payload = get_switches_response.json()
        assert "switches" in switches_payload
        assert any(sw["switch_id"] == switch_id for sw in switches_payload["switches"])

        # verify switch details
        get_switch_response = requests.get(f"{BASE_URL}/switches/{switch_id}")
        assert get_switch_response.status_code == 200
        switch_payload = get_switch_response.json()
        assert switch_payload["switch_name"] == switch_data["switch_name"]
        assert option_id in switch_payload["switch_option_ids"]
        assert switch_payload["scope_id"] == get_general_scope_id_global()

        # verify switch options for switch
        get_options_response = requests.get(f"{BASE_URL}/switches/{switch_id}/switch_options")
        assert get_options_response.status_code == 200
        options_payload = get_options_response.json()
        assert any(opt["switch_option_id"] == option_id for opt in options_payload["switch_options"])

        # verify action association for option
        get_action_response = requests.get(f"{BASE_URL}/switch_options/{option_id}/switch_action")
        assert get_action_response.status_code == 200
        action_payload = get_action_response.json()
        assert action_payload["switch_action_id"] == action_id
        assert action_payload["switch_action_name"] == action_data["switch_action_name"]

        # cleanup
        delete_switch = requests.delete(f"{BASE_URL}/switches/{switch_id}")
        assert delete_switch.status_code == 200
        requests.delete(f"{BASE_URL}/switch_options/{option_id}")
        requests.delete(f"{BASE_URL}/switch_actions/{action_id}")
        requests.delete(f"{BASE_URL}/parsers/{parser_id}")
