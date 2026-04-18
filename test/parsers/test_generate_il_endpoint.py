import io
import json
import zipfile

import requests

from ..utils import BASE_URL, generate_unique_name


class TestGenerateIlEndpoint:
    def test_generate_il_returns_compiler_layout_zip(self):
        parser_name = generate_unique_name("ExportParser")
        create_parser = requests.post(f"{BASE_URL}/parsers", json={"parser_name": parser_name})
        assert create_parser.status_code == 201
        parser_id = create_parser.json()["parser_id"]

        config_payload = {
            "entry_point": "general.Payload",
            "uses_tcp": True,
            "uses_udp": False,
            "uses_layer_2": False,
            "version": "1.0",
            "short_description": "Export test",
            "long_description": "Export route integration test",
        }
        create_config = requests.post(
            f"{BASE_URL}/parsers/{parser_id}/configuration",
            json=config_payload,
        )
        assert create_config.status_code == 201
        config_id = create_config.json()["configuration_id"]

        create_enum = requests.post(
            f"{BASE_URL}/parsers/{parser_id}/enums",
            json={
                "enum_name": "MessageType",
                "enum_reference": "",
                "enum_notes": "",
                "enum_size": 8,
                "enum_endianness": "big",
            },
        )
        assert create_enum.status_code == 201
        enum_id = create_enum.json()["enum_id"]

        create_enum_value = requests.post(
            f"{BASE_URL}/enums/{enum_id}/enum_values",
            json={
                "enum_value_name": "REQUEST",
                "enum_value": "1",
                "enum_log_value": "REQUEST",
                "enum_value_note": "",
            },
        )
        assert create_enum_value.status_code == 201

        create_object = requests.post(
            f"{BASE_URL}/parsers/{parser_id}/objects",
            json={
                "object_name": "Payload",
                "object_reference": "",
                "object_note": "",
                "log_independently": False,
                "log_with_parent": True,
            },
        )
        assert create_object.status_code == 201
        object_id = create_object.json()["object_id"]

        create_object_field = requests.post(
            f"{BASE_URL}/objects/{object_id}/object_fields",
            json={
                "object_field_offset": 0,
                "object_field_name": "messageType",
                "object_field_description": "Message Type",
                "object_field_type": "enum",
                "object_field_reference_type": "MessageType",
            },
        )
        assert create_object_field.status_code == 201

        create_action = requests.post(
            f"{BASE_URL}/switch_actions",
            json={
                "switch_action_name": "payload",
                "switch_action_type": "object",
                "switch_action_reference_type": "Payload",
                "switch_action_scope": "general",
            },
        )
        assert create_action.status_code == 201
        action_id = create_action.json()["switch_action_id"]

        create_switch = requests.post(
            f"{BASE_URL}/parsers/{parser_id}/switches",
            json={
                "switch_name": "PayloadSwitch",
                "switch_option_ids": [],
            },
        )
        assert create_switch.status_code == 201
        switch_id = create_switch.json()["switch_id"]

        create_option = requests.post(
            f"{BASE_URL}/switches/{switch_id}/switch_options",
            json={
                "switch_option_value": "REQUEST",
                "action_id": action_id,
            },
        )
        assert create_option.status_code == 201

        update_switch = requests.put(
            f"{BASE_URL}/switches/{switch_id}",
            json={"switch_option_ids": [create_option.json()["switch_option_id"]]},
        )
        assert update_switch.status_code == 204

        response = requests.get(f"{BASE_URL}/parsers/{parser_id}/generate_il")
        assert response.status_code == 200
        assert response.headers["Content-Type"].startswith("application/zip")

        archive = zipfile.ZipFile(io.BytesIO(response.content))
        names = sorted(archive.namelist())
        assert names == [
            "general/config.json",
            "general/enums.json",
            "general/objects.json",
            "general/switches.json",
        ]

        config_json = json.loads(archive.read("general/config.json"))
        enums_json = json.loads(archive.read("general/enums.json"))
        objects_json = json.loads(archive.read("general/objects.json"))
        switches_json = json.loads(archive.read("general/switches.json"))

        assert config_json["Protocol"] == parser_name
        assert config_json["EntryPoint"] == "general.Payload"
        assert config_json["Scopes"] == ["general"]

        assert enums_json[0]["name"] == "MessageType"
        assert enums_json[0]["referenceCount"] == 1

        assert objects_json[0]["name"] == "Payload"
        assert objects_json[0]["fields"][0]["type"] == "enum"
        assert objects_json[0]["fields"][0]["referenceType"] == "MessageType"
        assert objects_json[0]["fields"][0]["scope"] == "general"
        assert objects_json[0]["referenceCount"] == 1

        assert switches_json[0]["name"] == "PayloadSwitch"
        assert switches_json[0]["options"][0]["action"]["referenceType"] == "Payload"
        assert switches_json[0]["referenceCount"] == 0

        delete_parser = requests.delete(f"{BASE_URL}/parsers/{parser_id}")
        assert delete_parser.status_code == 204

        delete_config = requests.delete(f"{BASE_URL}/configurations/{config_id}")
        assert delete_config.status_code == 200
