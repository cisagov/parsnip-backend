import uuid
from datetime import datetime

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
            "enum_endianness": "little"
        }

    @staticmethod
    def get_enum_value_data():
        """Generate test data for creating an enum value"""
        return {
            "enum_field_name": generate_unique_name("EnumValue"),
            "enum_field_value": "1",
            "enum_log_value": "ENUM_ONE",
            "enum_field_note": "Test enum value note",
        }
    
    @staticmethod
    def get_bitfield_data():
        """Generate test data for creating a bitfield"""
        return {
            "bitfield_name": generate_unique_name("TestBitfield"),
            "bitfield_reference": "Test bitfield reference",
            "bitfield_note": "Test bitfield note", 
            "bitfield_size": 32,
            "bitfield_endianness": "little"
        }
    
    @staticmethod
    def get_object_data():
        """Generate test data for creating an object"""
        return {
            "name": generate_unique_name("TestObject"),
            "reference": "Test object reference",
            "note": "Test object note",
            "log_independently": True,
            "log_with_parent": False,
            "endianness": "big",
            "scope": "general"
        }
    
    @staticmethod
    def get_configuration_data():
        """Generate test data for creating a configuration"""
        return {
            "parser_name": generate_unique_name("TestConfig"),
            "entry_point": "test_entry",
            "uses_tcp_ip": True,
            "uses_layer_2": False,
            "uses_udp": False,
            "scope": ["general", "test"],
            "short_description": "Test configuration",
            "long_description": "Test configuration for API testing"
        }
    
    @staticmethod
    def get_switch_data():
        """Generate test data for creating a switch (note: this typically requires an object_id)"""
        return {
            "name": generate_unique_name("TestSwitch"),
            "reference": "Test switch reference",
            "note": "Test switch note",
            "switch_type": "test_type",
            "default_case": "default"
        }
