import pytest
from api.app import app  # Import the Flask app from the correct location
from flask import jsonify

@pytest.fixture
def client():
    # Use Flask's test client for making requests
    with app.test_client() as client:
        yield client  # Return the client for use in tests

def test_get_protoports(client):
    # Test GET /protoports route
    response = client.get('/protoports')
    assert response.status_code == 200  # Check if the response code is 200 OK
    assert isinstance(response.json, list)  # Make sure the response is a list

def test_post_protoport(client):
    # Test POST /protoports route
    data = {"parentProtocol": "HTTP", "portNum": 80}
    response = client.post('/protoports', json=data)
    assert response.status_code == 201  # Check if the protoport was added successfully

def test_get_protoport(client):
    # Test GET /protoports/<parentprotocol> route
    response = client.get('/protoports/HTTP')
    assert response.status_code == 200
    assert response.json['parentprotocol'] == "HTTP"

def test_delete_protoport(client):
    # Test DELETE /protoports/<parentprotocol> route
    response = client.delete('/protoports/HTTP')
    assert response.status_code == 204  # No content on successful delete

def test_put_protoport(client):
    # Test PUT /protoports/<parentprotocol> route
    data = {"parentProtocol": "HTTP", "portNum": 8080}
    response = client.put('/protoports/HTTP', json=data)
    assert response.status_code == 204  # No content on successful update

