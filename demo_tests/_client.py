import json
import sys
from typing import Any, Optional

import requests

TEXT_PREVIEW_LIMIT = 2000


class DemoClient:
    def __init__(self, base_url: str):
        self.base_url = base_url.rstrip('/')
        self.session = requests.Session()

    def request(self, method: str, path: str, json_body: Optional[dict] = None, expected: Optional[int] = None):
        log_request(method, path, json_body)
        url = f"{self.base_url}{path}"
        response = self.session.request(method, url, json=json_body)
        log_response(response)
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
    display_label = label
    if label.lower().startswith("after"):
        display_label = f"{label} (verification)"
    print(f"{display_label}:")
    if isinstance(data, (dict, list)):
        print(json.dumps(data, indent=2))
    else:
        print(data)


def log(message: str) -> None:
    print(message)


def exit_with_error(message: str) -> None:
    print(message, file=sys.stderr)
    raise SystemExit(1)


def log_request(method: str, path: str, payload: Optional[dict]) -> None:
    print("\n--- REQUEST")
    print(f"{method} {path}")
    if payload is not None:
        print("Payload:")
        print(json.dumps(payload, indent=2))


def log_response(response: requests.Response) -> None:
    print("--- RESPONSE")
    print(f"Status: {response.status_code}")
    content_type = response.headers.get("Content-Type", "")
    if content_type:
        print(f"Content-Type: {content_type}")

    body = _render_response_body(response, content_type)
    if body is None:
        print("Body: (empty)")
        return

    print("Body:")
    if isinstance(body, (dict, list)):
        print(json.dumps(body, indent=2))
    else:
        print(body)


def _render_response_body(response: requests.Response, content_type: str) -> Any:
    if response.status_code == 204:
        return None

    lowered = content_type.lower()
    if "application/json" in lowered:
        return DemoClient._safe_json(response)

    if lowered.startswith("text/") or "application/xml" in lowered:
        text = response.text
        if len(text) > TEXT_PREVIEW_LIMIT:
            return f"{text[:TEXT_PREVIEW_LIMIT]}... (truncated)"
        return text

    if response.content:
        return f"<{len(response.content)} bytes>"
    return None
