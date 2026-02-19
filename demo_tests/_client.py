import json
import sys
from typing import Any, Optional

import requests


class DemoClient:
    def __init__(self, base_url: str):
        self.base_url = base_url.rstrip('/')
        self.session = requests.Session()

    def request(self, method: str, path: str, json_body: Optional[dict] = None, expected: Optional[int] = None):
        url = f"{self.base_url}{path}"
        response = self.session.request(method, url, json=json_body)
        if expected is not None and response.status_code != expected:
            raise RuntimeError(
                f"{method} {path} expected {expected}, got {response.status_code}: {response.text}"
            )
        return response

    def get_json(self, path: str, expected: int = 200):
        response = self.request("GET", path, expected=expected)
        return self._safe_json(response)

    def post_json(self, path: str, payload: dict, expected: int = 201):
        response = self.request("POST", path, json_body=payload, expected=expected)
        return self._safe_json(response)

    def put_json(self, path: str, payload: dict, expected: int = 200):
        response = self.request("PUT", path, json_body=payload, expected=expected)
        return self._safe_json(response)

    def delete(self, path: str, expected: int = 204):
        return self.request("DELETE", path, expected=expected)

    @staticmethod
    def _safe_json(response: requests.Response) -> Any:
        try:
            return response.json()
        except ValueError:
            return response.text


def section(title: str) -> None:
    print("\n" + "=" * 80)
    print(title)
    print("=" * 80)


def show(label: str, data: Any) -> None:
    print(f"{label}:")
    if isinstance(data, (dict, list)):
        print(json.dumps(data, indent=2))
    else:
        print(data)


def log(message: str) -> None:
    print(message)


def exit_with_error(message: str) -> None:
    print(message, file=sys.stderr)
    raise SystemExit(1)
