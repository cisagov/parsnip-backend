from __future__ import annotations

import io
import traceback
from contextlib import redirect_stderr, redirect_stdout
from dataclasses import dataclass
from datetime import datetime, timezone
from time import perf_counter
from typing import List

from .demo_runner import ENDPOINTS, run_endpoint


@dataclass
class EndpointDemoResult:
    endpoint_name: str
    ok: bool
    exit_code: int
    duration_ms: int
    output: str


@dataclass
class FullMarkdownDemoResult:
    markdown_output: str
    ok: bool
    exit_code: int
    duration_ms: int
    num_endpoints: int
    num_passed: int
    num_failed: int


def _iso_now() -> str:
    return datetime.now(timezone.utc).isoformat()


def _capture_endpoint(endpoint_name: str, base_url: str) -> EndpointDemoResult:
    stdout_buffer = io.StringIO()
    stderr_buffer = io.StringIO()
    exit_code = 0

    start = perf_counter()
    try:
        with redirect_stdout(stdout_buffer), redirect_stderr(stderr_buffer):
            run_endpoint(endpoint_name, base_url=base_url)
    except Exception:  # noqa: BLE001
        exit_code = 1
        traceback.print_exc(file=stderr_buffer)
    duration_ms = int((perf_counter() - start) * 1000)

    output = stdout_buffer.getvalue().strip()
    stderr_output = stderr_buffer.getvalue().strip()
    if stderr_output:
        if output:
            output += "\n\n[stderr]\n"
        else:
            output = "[stderr]\n"
        output += stderr_output

    return EndpointDemoResult(
        endpoint_name=endpoint_name,
        ok=(exit_code == 0),
        exit_code=exit_code,
        duration_ms=duration_ms,
        output=output or "(no output)",
    )


def _fenced(text: str, language: str = "text") -> str:
    fence = "```"
    while fence in text:
        fence += "`"
    return f"{fence}{language}\n{text}\n{fence}"


def generate_full_demo_markdown(base_url: str = "http://localhost:5000") -> FullMarkdownDemoResult:
    endpoint_names = sorted(ENDPOINTS.keys())
    started_at = _iso_now()

    endpoint_results: List[EndpointDemoResult] = [
        _capture_endpoint(endpoint_name, base_url=base_url) for endpoint_name in endpoint_names
    ]

    finished_at = _iso_now()
    num_endpoints = len(endpoint_results)
    num_passed = sum(1 for result in endpoint_results if result.ok)
    num_failed = num_endpoints - num_passed
    total_duration_ms = sum(result.duration_ms for result in endpoint_results)

    lines: List[str] = []
    lines.append("# Full Demo Results (Markdown)")
    lines.append("")
    lines.append("This report is generated from all demo endpoint tests and formatted for docs readability.")
    lines.append("")
    lines.append("## Run Information")
    lines.append("")
    lines.append(f"- Base URL: `{base_url}`")
    lines.append(f"- Started At: `{started_at}`")
    lines.append(f"- Finished At: `{finished_at}`")
    lines.append(f"- Total Duration: `{total_duration_ms} ms`")
    lines.append(f"- Total Endpoints: `{num_endpoints}`")
    lines.append(f"- Passed: `{num_passed}`")
    lines.append(f"- Failed: `{num_failed}`")
    lines.append("")
    lines.append("## Endpoint Results")

    for index, result in enumerate(endpoint_results, start=1):
        status_text = "PASS" if result.ok else "FAIL"
        lines.append("")
        lines.append(f"### {index}. `{result.endpoint_name}`")
        lines.append("")
        lines.append(f"- Status: **{status_text}**")
        lines.append(f"- Exit Code: `{result.exit_code}`")
        lines.append(f"- Duration: `{result.duration_ms} ms`")
        lines.append("")
        lines.append(_fenced(result.output, "text"))

    if num_failed:
        lines.append("")
        lines.append("## Failures")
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
