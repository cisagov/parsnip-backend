import requests

from .utils import BASE_URL


def test_docker_containers_running():
    """Test that Docker containers are running and accessible."""
    response = requests.get(f"{BASE_URL}/health")
    assert response.status_code == 200


def test_api_health_check():
    """Test basic API health check"""
    response = requests.get(f"{BASE_URL}/health")
    assert response.status_code == 200
