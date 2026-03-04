#!/usr/bin/env python3
"""Local runner service for the MkDocs demo workbench.

Exposes HTTP endpoints to list and execute demo/tests with captured output.
This is intended for local development only.
"""

from __future__ import annotations

import argparse
import io
import json
import subprocess
import sys
import time
import traceback
from contextlib import redirect_stderr, redirect_stdout
from dataclasses import dataclass
from datetime import datetime, timezone
from http import HTTPStatus
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from typing import Callable, Dict, List, Tuple
from urllib.parse import urlparse

import requests

ROOT_DIR = Path(__file__).resolve().parents[1]
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from demo_tests.demo_runner import ENDPOINTS, run_endpoint  # noqa: E402


MAX_OUTPUT_CHARS = 400_000


def iso_now() -> str:
    return datetime.now(timezone.utc).isoformat()


def truncate_output(text: str) -> str:
    if len(text) <= MAX_OUTPUT_CHARS:
        return text
    extra = len(text) - MAX_OUTPUT_CHARS
    return text[:MAX_OUTPUT_CHARS] + f"\n\n... (truncated {extra} chars)"


@dataclass
class RunResult:
    ok: bool
    exit_code: int
    output: str
    duration_ms: int


@dataclass
class PytestCollection:
    node_ids: List[str]
    error: str | None


class CommandFailed(RuntimeError):
    def __init__(self, message: str, *, exit_code: int = 1):
        super().__init__(message)
        self.exit_code = exit_code


def to_markdown_html(markdown_text: str) -> str | None:
    """Convert markdown to HTML when the markdown package is available."""
    try:
        import markdown
    except ImportError:
        return None

    return markdown.markdown(
        markdown_text,
        extensions=["fenced_code", "tables", "sane_lists"],
    )


def run_callable(fn: Callable[[], None]) -> RunResult:
    out = io.StringIO()
    err = io.StringIO()
    start = time.perf_counter()
    exit_code = 0

    try:
        with redirect_stdout(out), redirect_stderr(err):
            fn()
    except Exception as exc:  # noqa: BLE001
        exit_code = getattr(exc, "exit_code", 1)
        traceback.print_exc(file=err)

    elapsed_ms = int((time.perf_counter() - start) * 1000)
    merged = out.getvalue()
    stderr_text = err.getvalue()
    if stderr_text:
        if merged and not merged.endswith("\n"):
            merged += "\n"
        merged += "\n[stderr]\n" + stderr_text

    return RunResult(
        ok=(exit_code == 0),
        exit_code=exit_code,
        output=truncate_output(merged),
        duration_ms=elapsed_ms,
    )


def collect_pytest_node_ids() -> PytestCollection:
    proc = subprocess.run(
        [sys.executable, "-m", "pytest", "--collect-only", "-q", "--color=no", "test"],
        cwd=str(ROOT_DIR),
        capture_output=True,
        text=True,
        check=False,
    )

    stdout = proc.stdout or ""
    stderr = proc.stderr or ""
    node_ids: List[str] = []
    for line in stdout.splitlines():
        item = line.strip()
        if not item:
            continue
        if item.startswith("="):
            continue
        if "::" not in item:
            continue
        if not item.startswith("test"):
            continue
        node_ids.append(item)

    unique_sorted = sorted(set(node_ids))
    if proc.returncode == 0:
        return PytestCollection(node_ids=unique_sorted, error=None)

    error_output = stdout
    if stderr:
        if error_output and not error_output.endswith("\n"):
            error_output += "\n"
        error_output += "\n[stderr]\n" + stderr
    error_output = truncate_output(error_output.strip())
    return PytestCollection(node_ids=unique_sorted, error=error_output or "pytest collect failed")


def build_demo_catalog() -> Tuple[List[Dict[str, str]], PytestCollection]:
    pytest_collection = collect_pytest_node_ids()

    items: List[Dict[str, str]] = [
        {
            "id": "demo:all",
            "label": "Demo Suite: all endpoints",
            "group": "Demo Suite",
        },
        {
            "id": "checks:read_only_smoke",
            "label": "Smoke: read-only API checks",
            "group": "Smoke Checks",
        },
        {
            "id": "checks:create_delete_smoke",
            "label": "Smoke: create/delete parser lifecycle",
            "group": "Smoke Checks",
        },
        {
            "id": "docs:format_output",
            "label": "Docs: formatted full demo output (all endpoints)",
            "group": "Docs",
        },
        {
            "id": "pytest:full",
            "label": "Pytest: full suite (-q)",
            "group": "Pytest",
        },
    ]

    for name in sorted(ENDPOINTS.keys()):
        items.append(
            {
                "id": f"demo:{name}",
                "label": f"Demo Endpoint: {name}",
                "group": "Demo Endpoints",
            }
        )

    for node_id in pytest_collection.node_ids:
        items.append(
            {
                "id": f"pytest:node:{node_id}",
                "label": node_id,
                "group": "Pytest Cases",
            }
        )

    return items, pytest_collection


def run_demo_all(base_url: str) -> None:
    print("API Demo Results")
    print(f"Base URL: {base_url}")
    print(f"Run at: {iso_now()}")

    failures: List[Tuple[str, str]] = []
    for name in sorted(ENDPOINTS.keys()):
        print("\n" + "=" * 80)
        print(f"Demo: {name}")
        print("=" * 80)
        try:
            run_endpoint(name, base_url=base_url)
        except Exception as exc:  # noqa: BLE001
            print(f"ERROR in {name}: {exc}")
            failures.append((name, str(exc)))

    if failures:
        print("\nFailures:")
        for name, message in failures:
            print(f"- {name}: {message}")
        raise RuntimeError("One or more demo endpoints failed")

    print("\nAll demo endpoints completed successfully.")


def run_read_only_smoke(base_url: str) -> None:
    checks = [
        ("GET /health", "/health", lambda d: isinstance(d, dict) and d.get("status") == "ok"),
        (
            "GET /",
            "/",
            lambda d: isinstance(d, dict) and isinstance(d.get("try"), list) and isinstance(d.get("message"), str),
        ),
        (
            "GET /parsers",
            "/parsers",
            lambda d: isinstance(d, dict) and isinstance(d.get("num_parsers"), int) and isinstance(d.get("parsers"), list),
        ),
        (
            "GET /enums",
            "/enums",
            lambda d: isinstance(d, dict) and isinstance(d.get("num_enums"), int) and isinstance(d.get("enums"), list),
        ),
        (
            "GET /bitfields",
            "/bitfields",
            lambda d: isinstance(d, dict)
            and isinstance(d.get("num_bitfields"), int)
            and isinstance(d.get("bitfields"), list),
        ),
        (
            "GET /objects",
            "/objects",
            lambda d: isinstance(d, dict) and isinstance(d.get("num_objects"), int) and isinstance(d.get("objects"), list),
        ),
        (
            "GET /switches",
            "/switches",
            lambda d: isinstance(d, dict) and isinstance(d.get("num_switches"), int) and isinstance(d.get("switches"), list),
        ),
        (
            "GET /dependencies",
            "/dependencies",
            lambda d: isinstance(d, dict)
            and isinstance(d.get("num_dependencies"), int)
            and isinstance(d.get("dependencies"), list),
        ),
    ]

    print("Read-only smoke checks")
    print(f"Base URL: {base_url}")

    for title, path, validator in checks:
        url = base_url.rstrip("/") + path
        resp = requests.get(url, timeout=12)
        print(f"- {title}: status={resp.status_code}")
        if resp.status_code != 200:
            raise RuntimeError(f"{title} failed with {resp.status_code}: {resp.text}")
        data = resp.json()
        if not validator(data):
            raise RuntimeError(f"{title} response shape is invalid: {json.dumps(data)}")

    print("All read-only smoke checks passed.")


def run_create_delete_smoke(base_url: str) -> None:
    parser_name = f"DocsSmoke_{int(time.time() * 1000)}"
    base = base_url.rstrip("/")

    print("Create/delete smoke check")
    print(f"Base URL: {base_url}")
    print(f"Parser name: {parser_name}")

    created = False
    try:
        create_resp = requests.post(f"{base}/parsers", json={"parser_name": parser_name}, timeout=12)
        print(f"- POST /parsers: status={create_resp.status_code}")
        if create_resp.status_code != 201:
            raise RuntimeError(f"Failed to create parser: {create_resp.text}")
        created = True

        get_resp = requests.get(f"{base}/parsers/{parser_name}", timeout=12)
        print(f"- GET /parsers/{parser_name}: status={get_resp.status_code}")
        if get_resp.status_code != 200:
            raise RuntimeError(f"Failed to fetch parser: {get_resp.text}")

        delete_resp = requests.delete(f"{base}/parsers/{parser_name}", timeout=12)
        print(f"- DELETE /parsers/{parser_name}: status={delete_resp.status_code}")
        if delete_resp.status_code != 204:
            raise RuntimeError(f"Failed to delete parser: {delete_resp.text}")
        created = False

        print("Create/delete smoke check passed.")
    finally:
        if created:
            cleanup_resp = requests.delete(f"{base}/parsers/{parser_name}", timeout=12)
            print(f"- cleanup DELETE /parsers/{parser_name}: status={cleanup_resp.status_code}")


def _format_markdown_code_block(text: str, language: str = "text") -> str:
    fence = "```"
    while fence in text:
        fence += "`"
    return f"{fence}{language}\n{text}\n{fence}"


def run_docs_format_output(base_url: str) -> RunResult:
    endpoint_names = sorted(ENDPOINTS.keys())
    total = len(endpoint_names)
    started = iso_now()

    failures: List[Tuple[str, str]] = []
    passed = 0
    total_duration_ms = 0
    lines: List[str] = []

    lines.append("# Docs Workbench: Full Demo Output")
    lines.append("")
    lines.append("This run executes every endpoint demo and renders in markdown for in-doc reading.")
    lines.append("")
    lines.append("## Run Metadata")
    lines.append("")
    lines.append(f"- Base URL: `{base_url}`")
    lines.append(f"- Started At: `{started}`")
    lines.append(f"- Total Endpoint Demos: `{total}`")
    lines.append("")
    lines.append("## Demo Results")

    for index, endpoint_name in enumerate(endpoint_names, start=1):
        result = run_callable(lambda name=endpoint_name: run_endpoint(name, base_url=base_url))
        total_duration_ms += result.duration_ms
        status = "PASS" if result.ok else "FAIL"
        endpoint_output = result.output.strip() or "(no output)"

        lines.append("")
        lines.append(f"### [{index:02d}/{total:02d}] `{endpoint_name}`")
        lines.append("")
        lines.append(f"- Status: **{status}**")
        lines.append(f"- Exit Code: `{result.exit_code}`")
        lines.append(f"- Duration: `{result.duration_ms} ms`")
        lines.append("")
        lines.append(_format_markdown_code_block(endpoint_output, "text"))

        if not result.ok:
            failures.append((endpoint_name, "endpoint demo failed"))
            continue
        passed += 1

    finished = iso_now()
    failed = len(failures)
    lines.append("")
    lines.append("## Summary")
    lines.append("")
    lines.append("| Metric | Value |")
    lines.append("| --- | --- |")
    lines.append(f"| Started At | `{started}` |")
    lines.append(f"| Finished At | `{finished}` |")
    lines.append(f"| Passed | `{passed}` |")
    lines.append(f"| Failed | `{failed}` |")
    lines.append(f"| Total | `{total}` |")
    lines.append(f"| Total Duration | `{total_duration_ms} ms` |")

    if failures:
        lines.append("")
        lines.append("## Failed Demos")
        lines.append("")
        for name, reason in failures:
            lines.append(f"- `{name}`: {reason}")
    else:
        lines.append("")
        lines.append("All endpoint demos completed successfully.")

    output = "\n".join(lines).strip() + "\n"
    return RunResult(
        ok=(failed == 0),
        exit_code=0 if failed == 0 else 1,
        output=truncate_output(output),
        duration_ms=total_duration_ms,
    )


def run_pytest(args: List[str]) -> None:
    proc = subprocess.run(
        [sys.executable, "-m", "pytest", "--color=no", *args],
        cwd=str(ROOT_DIR),
        capture_output=True,
        text=True,
        check=False,
    )
    if proc.stdout:
        print(proc.stdout.rstrip())
    if proc.stderr:
        print("\n[stderr]")
        print(proc.stderr.rstrip())
    if proc.returncode != 0:
        raise CommandFailed(f"pytest failed with exit code {proc.returncode}", exit_code=proc.returncode)


def run_pytest_full() -> None:
    run_pytest(["-q"])


def run_pytest_node(node_id: str) -> None:
    run_pytest(["-q", node_id])


class RunnerHandler(BaseHTTPRequestHandler):
    server_version = "DocsWorkbenchRunner/1.0"

    def _send_json(self, status: int, body: Dict) -> None:
        payload = json.dumps(body).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(payload)))
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Methods", "GET, POST, OPTIONS")
        self.send_header("Access-Control-Allow-Headers", "Content-Type")
        self.end_headers()
        self.wfile.write(payload)

    def do_OPTIONS(self):  # noqa: N802
        self.send_response(HTTPStatus.NO_CONTENT)
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Methods", "GET, POST, OPTIONS")
        self.send_header("Access-Control-Allow-Headers", "Content-Type")
        self.end_headers()

    def do_GET(self):  # noqa: N802
        parsed = urlparse(self.path)
        if parsed.path == "/health":
            self._send_json(HTTPStatus.OK, {"status": "ok"})
            return

        if parsed.path == "/endpoints":
            endpoints, pytest_collection = build_demo_catalog()
            payload: Dict[str, object] = {
                "generated_at": iso_now(),
                "num_endpoints": len(endpoints),
                "endpoints": endpoints,
                "num_pytest_cases": len(pytest_collection.node_ids),
            }
            if pytest_collection.error:
                payload["pytest_collect_error"] = pytest_collection.error
            self._send_json(HTTPStatus.OK, payload)
            return

        self._send_json(HTTPStatus.NOT_FOUND, {"error": "not found"})

    def do_POST(self):  # noqa: N802
        parsed = urlparse(self.path)
        if parsed.path != "/run":
            self._send_json(HTTPStatus.NOT_FOUND, {"error": "not found"})
            return

        content_length = int(self.headers.get("Content-Length", "0"))
        raw = self.rfile.read(content_length) if content_length > 0 else b"{}"
        try:
            payload = json.loads(raw.decode("utf-8"))
        except json.JSONDecodeError:
            self._send_json(HTTPStatus.BAD_REQUEST, {"error": "invalid JSON"})
            return

        test_id = payload.get("id")
        base_url = payload.get("base_url") or self.server.base_url  # type: ignore[attr-defined]
        if not isinstance(test_id, str):
            self._send_json(HTTPStatus.BAD_REQUEST, {"error": "id is required"})
            return

        started = iso_now()
        output_format = "text"
        output_html: str | None = None

        if test_id == "docs:format_output":
            result = run_docs_format_output(base_url)
            output_format = "markdown"
            output_html = to_markdown_html(result.output)
        else:

            def dispatch() -> None:
                if test_id == "demo:all":
                    run_demo_all(base_url)
                    return

                if test_id.startswith("demo:"):
                    endpoint_name = test_id.split(":", 1)[1]
                    if endpoint_name not in ENDPOINTS:
                        raise RuntimeError(f"Unknown demo endpoint: {endpoint_name}")
                    run_endpoint(endpoint_name, base_url=base_url)
                    return

                if test_id == "checks:read_only_smoke":
                    run_read_only_smoke(base_url)
                    return

                if test_id == "checks:create_delete_smoke":
                    run_create_delete_smoke(base_url)
                    return

                if test_id == "pytest:full":
                    run_pytest_full()
                    return

                if test_id.startswith("pytest:node:"):
                    node_id = test_id.removeprefix("pytest:node:")
                    if not node_id:
                        raise RuntimeError("Missing pytest node id")
                    run_pytest_node(node_id)
                    return

                raise RuntimeError(f"Unsupported test id: {test_id}")

            result = run_callable(dispatch)
        finished = iso_now()
        self._send_json(
            HTTPStatus.OK,
            {
                "id": test_id,
                "base_url": base_url,
                "started_at": started,
                "finished_at": finished,
                "ok": result.ok,
                "exit_code": result.exit_code,
                "duration_ms": result.duration_ms,
                "output": result.output,
                "output_format": output_format,
                "output_html": output_html,
            },
        )


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Run demo/tests for MkDocs workbench")
    parser.add_argument("--host", default="127.0.0.1")
    parser.add_argument("--port", type=int, default=8765)
    parser.add_argument("--base-url", default="http://localhost:5000")
    return parser.parse_args()


def main() -> int:
    args = parse_args()

    server = ThreadingHTTPServer((args.host, args.port), RunnerHandler)
    server.base_url = args.base_url  # type: ignore[attr-defined]

    print(f"Docs workbench runner listening on http://{args.host}:{args.port}")
    print(f"Default API base URL: {args.base_url}")

    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
