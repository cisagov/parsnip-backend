from __future__ import annotations

import json
import traceback
from contextlib import contextmanager
from dataclasses import dataclass, field
from datetime import datetime, timezone
from time import perf_counter
from typing import Any, List

import requests

from . import demo_runner

TEXT_PREVIEW_LIMIT = 4000


@dataclass
class DemoHttpExchange:
    sequence: int
    method: str
    path: str
    url: str
    expected_status: int | None
    request_body: dict | None
    status_code: int
    response_content_type: str
    response_body: Any
    duration_ms: int


@dataclass
class EndpointMarkdownDemoResult:
    endpoint_name: str
    ok: bool
    exit_code: int
    duration_ms: int
    exchanges: List[DemoHttpExchange] = field(default_factory=list)
    error_traceback: str | None = None


@dataclass
class FullMarkdownDemoResult:
    markdown_output: str
    ok: bool
    exit_code: int
    duration_ms: int
    num_endpoints: int
    num_passed: int
    num_failed: int


class MarkdownDemoClient:
    instances: List["MarkdownDemoClient"] = []

    def __init__(self, base_url: str):
        self.base_url = base_url.rstrip("/")
        self.session = requests.Session()
        self._request_counter = 0
        self.exchanges: List[DemoHttpExchange] = []
        type(self).instances.append(self)

    def request(self, method: str, path: str, json_body: dict | None = None, expected: int | None = None):
        self._request_counter += 1
        sequence = self._request_counter
        url = f"{self.base_url}{path}"

        start = perf_counter()
        response = self.session.request(method, url, json=json_body)
        duration_ms = int((perf_counter() - start) * 1000)

        content_type = response.headers.get("Content-Type", "")
        body = self._render_response_body(response, content_type)
        self.exchanges.append(
            DemoHttpExchange(
                sequence=sequence,
                method=method,
                path=path,
                url=url,
                expected_status=expected,
                request_body=json_body,
                status_code=response.status_code,
                response_content_type=content_type,
                response_body=body,
                duration_ms=duration_ms,
            )
        )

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

    @classmethod
    def _render_response_body(cls, response: requests.Response, content_type: str) -> Any:
        if response.status_code == 204:
            return None

        lowered = content_type.lower()
        if "application/json" in lowered:
            return cls._safe_json(response)

        if lowered.startswith("text/") or "application/xml" in lowered:
            text = response.text
            if len(text) > TEXT_PREVIEW_LIMIT:
                return f"{text[:TEXT_PREVIEW_LIMIT]}... (truncated)"
            return text

        if response.content:
            return f"<{len(response.content)} bytes>"
        return None


@contextmanager
def _patch_demo_runner_for_markdown() -> None:
    original_client = demo_runner.DemoClient
    original_section = demo_runner.section
    original_show = demo_runner.show
    original_log = demo_runner.log

    def _noop(*_args, **_kwargs) -> None:
        return None

    demo_runner.DemoClient = MarkdownDemoClient
    demo_runner.section = _noop
    demo_runner.show = _noop
    demo_runner.log = _noop

    try:
        yield
    finally:
        demo_runner.DemoClient = original_client
        demo_runner.section = original_section
        demo_runner.show = original_show
        demo_runner.log = original_log


def _iso_now() -> str:
    return datetime.now(timezone.utc).isoformat()


def _fenced_text(text: str, language: str = "text") -> str:
    fence = "```"
    while fence in text:
        fence += "`"
    return f"{fence}{language}\n{text}\n{fence}"


def _format_body(body: Any) -> str:
    if body is None:
        return "_No body_"
    if isinstance(body, (dict, list)):
        return _fenced_text(json.dumps(body, indent=2, sort_keys=True), "json")
    return _fenced_text(str(body), "text")


def _run_endpoint_markdown(endpoint_name: str, base_url: str) -> EndpointMarkdownDemoResult:
    start = perf_counter()
    exit_code = 0
    error_traceback = None

    before_instances = len(MarkdownDemoClient.instances)
    with _patch_demo_runner_for_markdown():
        try:
            demo_runner.run_endpoint(endpoint_name, base_url=base_url)
        except Exception:  # noqa: BLE001
            exit_code = 1
            error_traceback = traceback.format_exc()

    duration_ms = int((perf_counter() - start) * 1000)

    endpoint_client = None
    if len(MarkdownDemoClient.instances) > before_instances:
        endpoint_client = MarkdownDemoClient.instances[before_instances]

    exchanges = endpoint_client.exchanges if endpoint_client else []
    if endpoint_client:
        endpoint_client.session.close()

    return EndpointMarkdownDemoResult(
        endpoint_name=endpoint_name,
        ok=(exit_code == 0),
        exit_code=exit_code,
        duration_ms=duration_ms,
        exchanges=exchanges,
        error_traceback=error_traceback,
    )


def generate_full_demo_markdown(base_url: str = "http://localhost:5000") -> FullMarkdownDemoResult:
    endpoint_names = sorted(demo_runner.ENDPOINTS.keys())
    MarkdownDemoClient.instances = []

    started_at = _iso_now()
    endpoint_results = [
        _run_endpoint_markdown(endpoint_name=endpoint_name, base_url=base_url)
        for endpoint_name in endpoint_names
    ]
    finished_at = _iso_now()

    num_endpoints = len(endpoint_results)
    num_passed = sum(1 for result in endpoint_results if result.ok)
    num_failed = num_endpoints - num_passed
    total_duration_ms = sum(result.duration_ms for result in endpoint_results)
    total_exchanges = sum(len(result.exchanges) for result in endpoint_results)

    lines: List[str] = []
    lines.append("# Full Demo Results (Markdown)")
    lines.append("")
    lines.append("This report is generated from all demo endpoint tests with structured request/response markdown formatting.")
    lines.append("")
    lines.append("## Run Information")
    lines.append("")
    lines.append(f"- Base URL: `{base_url}`")
    lines.append(f"- Started At: `{started_at}`")
    lines.append(f"- Finished At: `{finished_at}`")
    lines.append(f"- Total Endpoints: `{num_endpoints}`")
    lines.append(f"- Passed: `{num_passed}`")
    lines.append(f"- Failed: `{num_failed}`")
    lines.append(f"- Total HTTP Exchanges: `{total_exchanges}`")
    lines.append(f"- Total Duration: `{total_duration_ms} ms`")
    lines.append("")
    lines.append("## Endpoint Results")

    for index, result in enumerate(endpoint_results, start=1):
        status_label = "PASS" if result.ok else "FAIL"
        lines.append("")
        lines.append(f"### {index}. `{result.endpoint_name}`")
        lines.append("")
        lines.append(f"- Status: **{status_label}**")
        lines.append(f"- Exit Code: `{result.exit_code}`")
        lines.append(f"- Duration: `{result.duration_ms} ms`")
        lines.append(f"- HTTP Exchanges: `{len(result.exchanges)}`")

        if not result.exchanges:
            lines.append("")
            lines.append("_No HTTP exchanges were captured for this endpoint._")

        for exchange in result.exchanges:
            lines.append("")
            lines.append(f"#### Exchange {exchange.sequence}")
            lines.append("")
            lines.append("##### Request")
            lines.append(f"- Method: `{exchange.method}`")
            lines.append(f"- Path: `{exchange.path}`")
            lines.append(f"- URL: `{exchange.url}`")
            if exchange.expected_status is None:
                lines.append("- Expected Status: _not specified_")
            else:
                lines.append(f"- Expected Status: `{exchange.expected_status}`")
            lines.append("")
            lines.append("Request Body:")
            lines.append("")
            lines.append(_format_body(exchange.request_body))

            lines.append("")
            lines.append("##### Response")
            lines.append(f"- Status Code: `{exchange.status_code}`")
            lines.append(f"- Duration: `{exchange.duration_ms} ms`")
            if exchange.response_content_type:
                lines.append(f"- Content-Type: `{exchange.response_content_type}`")
            else:
                lines.append("- Content-Type: _none_")
            lines.append("")
            lines.append("Response Body:")
            lines.append("")
            lines.append(_format_body(exchange.response_body))

        if result.error_traceback:
            lines.append("")
            lines.append("##### Endpoint Error")
            lines.append("")
            lines.append(_fenced_text(result.error_traceback.strip(), "text"))

    if num_failed:
        lines.append("")
        lines.append("## Failed Endpoints")
        lines.append("")
        for result in endpoint_results:
            if not result.ok:
                lines.append(f"- `{result.endpoint_name}`")
    else:
        lines.append("")
        lines.append("All endpoint demos completed successfully.")

    markdown_output = "\n".join(lines).strip() + "\n"
    return FullMarkdownDemoResult(
        markdown_output=markdown_output,
        ok=(num_failed == 0),
        exit_code=0 if num_failed == 0 else 1,
        duration_ms=total_duration_ms,
        num_endpoints=num_endpoints,
        num_passed=num_passed,
        num_failed=num_failed,
    )
