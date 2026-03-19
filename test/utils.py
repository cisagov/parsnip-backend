import uuid
from datetime import datetime
import requests

APP_PORT = "5000"
BASE_URL = f"http://localhost:{APP_PORT}"

def generate_unique_name(prefix="Test"):
    """Generate a unique name with timestamp and UUID for testing"""
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    unique_id = uuid.uuid4().hex[:8]
    return f"{prefix}_{timestamp}_{unique_id}"

class TestData:
    """Test data fixtures for all blueprint endpoints"""
    
    @staticmethod
    def get_enum_data():
        """Generate test data for creating an enum"""
        return {
            "enum_name": generate_unique_name("TestEnum"),
            "enum_reference": "Test enum reference",
            "enum_notes": "Test enum note",
            "enum_size": 8,
            "enum_endianness": "little",
            "scope_id": get_general_scope_id_global(),
        }

    @staticmethod
    def get_enum_value_data():
        """Generate test data for creating an enum value"""
        return {
            "enum_value_name": generate_unique_name("EnumValue"),
            "enum_value": "1",
            "enum_log_value": "ENUM_ONE",
            "enum_value_note": "Test enum value note",
        }
    
    @staticmethod
    def get_bitfield_data():
        """Generate test data for creating a bitfield"""
        return {
            "bitfield_name": generate_unique_name("TestBitfield"),
            "bitfield_reference": "Test bitfield reference",
            "bitfield_note": "Test bitfield note", 
            "bitfield_size": 32,
            "bitfield_endianness": "little",
            "scope_id": get_general_scope_id_global(),
        }
    
    @staticmethod
    def get_object_data():
        """Generate test data for creating an object"""
        return {
            "object_name": generate_unique_name("TestObject"),
            "object_reference": "Test object reference",
            "object_note": "Test object note",
            "log_independently": True,
            "log_with_parent": False,
            "scope_id": get_general_scope_id_global(),
        }
    
    @staticmethod
    def get_configuration_data():
        """Generate test data for creating a configuration"""
        return {
            "entry_point": "test_entry",
            "uses_tcp": True,
            "uses_layer_2": False,
            "uses_udp": False,
            "version": "1.0.0",
            "short_description": "Test configuration",
            "long_description": "Test configuration for API testing"
        }
    
    @staticmethod
    def get_switch_data():
        """Generate test data for creating a switch"""
        return {
            "switch_name": generate_unique_name("TestSwitch"),
            "switch_option_ids": [],
            "scope_id": get_general_scope_id_global(),
        }

    @staticmethod
    def get_switch_action_data():
        """Generate test data for creating a switch action"""
        return {
            "switch_action_name": generate_unique_name("SwitchAction"),
            "switch_action_type": "uint",
            "switch_action_reference_type": "uint",
            "switch_action_scope": "general",
        }

    @staticmethod
    def get_switch_option_data(action_id):
        """Generate test data for creating a switch option"""
        return {
            "switch_option_value": generate_unique_name("SwitchOption"),
            "action_id": action_id,
        }

    @staticmethod
    def get_dependency_data():
        """Generate test data for creating a dependency"""
        return {
            "name": generate_unique_name("Dependency"),
            "type": "uint",
            "size": 8,
            "reference_type": "uint",
            "scope": "general",
            "description": "Test dependency description",
            "notes": "Test dependency notes",
            "endianness": "little",
        }


def get_general_scope_id_global():
    response = requests.get(f"{BASE_URL}/scopes")
    assert response.status_code == 200
    scopes = response.json()["scopes"]
    for scope in scopes:
        if scope["name"] == "general" and scope.get("configuration_id") is None:
            return scope["scope_id"]

    create_response = requests.post(f"{BASE_URL}/scopes", json={"name": "general"})
    assert create_response.status_code == 201
    return create_response.json()["scope_id"]


def get_general_scope_id_for_configuration(configuration_id: int) -> int:
    response = requests.get(f"{BASE_URL}/configurations/{configuration_id}/scopes")
    assert response.status_code == 200
    scopes = response.json()["scopes"]
    for scope in scopes:
        if scope["name"] == "general":
            return scope["scope_id"]

    create_response = requests.post(
        f"{BASE_URL}/configurations/{configuration_id}/scopes",
        json={"name": "general"},
    )
    assert create_response.status_code == 201
    return create_response.json()["scope_id"]
