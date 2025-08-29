import requests
import zipfile
import json
import io
import pytest
from flask import Flask
from flask_sqlalchemy import SQLAlchemy
import uuid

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
def new_object_data():
    """
    Fixture to add a new object with a unique name and return its ID and name.
    This runs once per module.
    """
    unique_name = f"TestObject_{uuid.uuid4().hex}"
    data = {
        "name": unique_name,
        "reference": "TestRef",
        "note": "TestNote",
        "log_independently": True,
        "log_with_parent": False,
        "endianness": "big",
        "scope": "global"
    }
    response = requests.post(f"{BASE_URL}/objects", json=data)
    assert response.status_code == 201
    assert response.json()["message"].startswith("Object")

    # Get the ID of the newly created object
    response = requests.get(f"{BASE_URL}/objects/{unique_name}")
    assert response.status_code == 200
    obj_data = response.json()
    return {"id": obj_data["id"], "name": unique_name}

def test_add_object_field(new_object_data):
    """
    Tests adding a new object field.
    """
    object_id = new_object_data["id"]
    data = {
        "offset": 0,
        "name": "TestField",
        "description": "A test field",
        "type": "uint",
        "size": 8,
        "notes": "Field notes",
        "reference_type": None,
        "element_type": None,
        "reference_scope": None,
        "inputs": {},
        "additional_inputs": {},
        "conditional_fields": {},
        "until_condition": {}
    }
    response = requests.post(f"{BASE_URL}/objects/{object_id}/fields", json=data)
    assert response.status_code == 201
    assert response.json()["message"] == "Object field added successfully."

def test_add_object_dependency(new_object_data):
    """
    Tests adding a new object dependency.
    """
    object_id = new_object_data["id"]
    data = {
        "name": "TestDependency",
        "type": "enum",
        "description": "A test dependency",
        "notes": "Dependency notes",
        "endianness": "little",
        "size": 16,
        "reference_type": "SomeEnum",
        "reference_scope": "local"
    }
    response = requests.post(f"{BASE_URL}/objects/{object_id}/dependencies", json=data)
    assert response.status_code == 201
    assert response.json()["message"] == "Object dependency added successfully."

def test_download_objects(new_object_data):
    """
    Tests downloading the objects and verifying the content.
    """
    object_id = new_object_data["id"]
    object_name = new_object_data["name"]

    # Add a field and dependency first to ensure they are included in the download
    test_add_object_field(new_object_data)
    test_add_object_dependency(new_object_data)

    response = requests.get(f"{BASE_URL}/objects/download")
    assert response.status_code == 200
    assert response.headers["Content-Type"] == "application/zip"

    with zipfile.ZipFile(io.BytesIO(response.content)) as z:
        with z.open("objects.json") as f:
            objects_json = json.load(f)

    assert isinstance(objects_json, list)
    assert len(objects_json) > 0

    found_object = None
    for obj in objects_json:
        if obj["Name"] == object_name:
            found_object = obj
            break
    assert found_object is not None, f"Could not find object with name {object_name} in downloaded JSON."

    assert found_object["Name"] == object_name
    assert found_object["Reference"] == "TestRef"
    assert found_object["Notes"] == "TestNote"
    assert found_object["LogIndependently"] == True
    assert found_object["LogWithParent"] == False
    assert found_object["Endianness"] == "big"
    assert found_object["Scope"] == "global"

    assert len(found_object["DependsOn"]) > 0
    assert found_object["DependsOn"][0]["Name"] == "TestDependency"

    assert len(found_object["Fields"]) > 0
    assert found_object["Fields"][0]["Name"] == "TestField"
