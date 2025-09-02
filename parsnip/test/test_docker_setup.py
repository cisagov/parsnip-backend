import subprocess
import time
import requests
import pytest

from .utils import BASE_URL

DOCKER_COMPOSE_FILE = "../docker-compose.yml"

class DockerManager:
    @staticmethod
    def start_docker():
        """Start Docker containers and wait for API to be ready"""
        print("Starting Docker containers...")
        result = subprocess.run(
            ["docker-compose", "-f", DOCKER_COMPOSE_FILE, "up", "-d"],
            capture_output=True,
            text=True
        )
        if result.returncode != 0:
            raise Exception(f"Failed to start Docker: {result.stderr}")
        
        # Wait for API to be ready
        max_retries = 30
        for i in range(max_retries):
            try:
                response = requests.get(f"{BASE_URL}/export_data", timeout=5)
                if response.status_code == 200:
                    print("API is ready!")
                    return True
            except requests.exceptions.RequestException:
                pass
            
            print(f"Waiting for API to be ready... ({i+1}/{max_retries})")
            time.sleep(2)
        
        raise Exception("API failed to become ready within timeout period")
    
    @staticmethod
    def stop_docker():
        """Stop and clean up Docker containers"""
        print("Stopping Docker containers...")
        result = subprocess.run(
            ["docker-compose", "-f", DOCKER_COMPOSE_FILE, "down", "-v"],
            capture_output=True,
            text=True
        )
        if result.returncode != 0:
            print(f"Warning: Failed to stop Docker cleanly: {result.stderr}")
    
    @staticmethod
    def is_docker_running():
        """Check if Docker containers are running"""
        try:
            response = requests.get(f"{BASE_URL}/export_data", timeout=5)
            return response.status_code == 200
        except requests.exceptions.RequestException:
            return False


@pytest.fixture(scope="session", autouse=True)
def docker_environment():
    """Setup and teardown Docker environment for test session"""
    docker_manager = DockerManager()
    
    # Start Docker if not already running
    if not docker_manager.is_docker_running():
        docker_manager.start_docker()
    
    yield docker_manager
    
    # Optional: Stop Docker after tests (uncomment if desired)
    # docker_manager.stop_docker()


def test_docker_containers_running():
    """Test that Docker containers are running and accessible"""
    assert DockerManager.is_docker_running(), "Docker containers are not running or API is not accessible"


def test_api_health_check():
    """Test basic API health check"""
    response = requests.get(f"{BASE_URL}/export_data")
    assert response.status_code == 200
    assert response.headers.get("Content-Type") == "application/json"