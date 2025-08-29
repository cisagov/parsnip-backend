import requests
import zipfile
import json
import io
import pytest
from flask import Flask
from flask_sqlalchemy import SQLAlchemy
import uuid # Import uuid for unique names

# Create a dummy Flask app for the test session
app = Flask(__name__)
app.config['SQLALCHEMY_DATABASE_URI'] = 'postgresql://user:password@db/mydb'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
db = SQLAlchemy(app)

BASE_URL = "http://api:5000"

@pytest.fixture(scope="session", autouse=True)
def cleanup():
    """
    Clean up the database before each test session.
    """
    print("Attempting to clean up database...")
    with app.app_context():
        try:
            db.drop_all()
            db.create_all()
            print("Database cleaned up successfully.")
        except Exception as e:
            print(f"Error during database cleanup: {e}")

@pytest.fixture(scope="module")
def new_enum_data(): # Renamed fixture to return a dictionary
    """
    Fixture to add a new enum with a unique name and return its ID and name.
    This runs once per module.
    """
    unique_name = f"TestEnum_{uuid.uuid4().hex}" # Generate a unique name
    data = {"name": unique_name, "size": 8}
    response = requests.post(f"{BASE_URL}/enums", json=data)
    assert response.status_code == 201
    response = requests.get(f"{BASE_URL}/enums")
    enums = response.json()
    # Find the enum with the unique name
    for enum in enums:
        if enum["name"] == unique_name:
            return {"id": enum["id"], "name": unique_name} # Return both ID and name
    pytest.fail(f"Could not find enum with unique name: {unique_name}")


def test_add_enum_value(new_enum_data): # Use new_enum_data fixture
    """
    Tests adding a new enum value.
    """
    enum_id = new_enum_data["id"] # Get ID from fixture data
    data = {"field_name": "TestValue", "field_value": "1", "log_value": "Test Log Value"}
    response = requests.post(f"{BASE_URL}/enums/{enum_id}/values", json=data)
    assert response.status_code == 201
    assert response.json()["message"] == "Enum value added successfully."

def test_download_enums(new_enum_data): # Use new_enum_data fixture
    """
    Tests downloading the enums and verifying the content.
    """
    enum_id = new_enum_data["id"]
    enum_name = new_enum_data["name"] # Get name from fixture data

    # Add a value first
    data = {"field_name": "TestValue", "field_value": "1", "log_value": "Test Log Value"}
    requests.post(f"{BASE_URL}/enums/{enum_id}/values", json=data)

    response = requests.get(f"{BASE_URL}/enums/download")
    assert response.status_code == 200
    assert response.headers["Content-Type"] == "application/zip"

    with zipfile.ZipFile(io.BytesIO(response.content)) as z:
        with z.open("enums.json") as f:
            enums_json = json.load(f)

    assert isinstance(enums_json, list)
    assert len(enums_json) > 0
    
    # Find the enum with the matching unique name
    found_enum = None
    for enum in enums_json:
        if enum["name"] == enum_name:
            found_enum = enum
            break
    assert found_enum is not None, f"Could not find enum with name {enum_name} in downloaded JSON."

    assert found_enum["name"] == enum_name
    assert len(found_enum["values"]) > 0
    assert found_enum["values"][0]["name"] == "TestValue"