import os
import subprocess
import time
import shutil

import pytest
import requests

from .utils import BASE_URL


DOCKER_COMPOSE_FILE = os.path.abspath(
    os.path.join(os.path.dirname(__file__), "..", "docker-compose.yml")
)


class DockerManager:
    @staticmethod
    def _compose_cmd():
        if shutil.which("docker-compose"):
            return ["docker-compose"]
        if shutil.which("docker"):
            result = subprocess.run(
                ["docker", "compose", "version"],
                capture_output=True,
                text=True,
            )
            if result.returncode == 0:
                return ["docker", "compose"]
        raise RuntimeError("Docker Compose is required (docker-compose or docker compose).")

    @staticmethod
    def start_docker():
        """Start Docker containers and wait for API to be ready."""
        print("Starting Docker containers...")
        compose_cmd = DockerManager._compose_cmd()
        result = subprocess.run(
            compose_cmd + ["-f", DOCKER_COMPOSE_FILE, "up", "-d"],
            capture_output=True,
            text=True,
        )
        if result.returncode != 0:
            raise Exception(f"Failed to start Docker: {result.stderr}")

        # Wait for API to be ready
        max_retries = 30
        for i in range(max_retries):
            try:
                response = requests.get(f"{BASE_URL}/health", timeout=5)
                if response.status_code == 200:
                    print("API is ready!")
                    return True
            except requests.exceptions.RequestException:
                pass

            print(f"Waiting for API to be ready... ({i+1}/{max_retries})")
            time.sleep(2)

        raise Exception("API failed to become ready within timeout period")

    @staticmethod
    def is_docker_running():
        """Check if Docker containers are running."""
        try:
            response = requests.get(f"{BASE_URL}/health", timeout=5)
            return response.status_code == 200
        except requests.exceptions.RequestException:
            return False


@pytest.fixture(scope="session", autouse=True)
def docker_environment():
    """Ensure Docker environment is up for the test session."""
    docker_manager = DockerManager()

    if not docker_manager.is_docker_running():
        docker_manager.start_docker()

    yield docker_manager
