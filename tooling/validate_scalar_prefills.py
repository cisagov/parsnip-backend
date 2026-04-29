#!/usr/bin/env python3
"""Validate that Scalar prefilled examples execute successfully."""

from __future__ import annotations

import argparse
import importlib.util
import sys
from pathlib import Path
from typing import Any

import requests


ROOT_DIR = Path(__file__).resolve().parents[1]
API_DIR = ROOT_DIR / "api"

if str(API_DIR) not in sys.path:
    sys.path.insert(0, str(API_DIR))

from api import app  # noqa: E402


SKIP_OPERATIONS = {
    ("post", "/parsers/compile"): "requires multipart upload and the external compiler service",
    ("post", "/parsers/{parser_id}/compile"): "requires the external compiler service",
}


def load_module(path: Path, module_name: str):
    spec = importlib.util.spec_from_file_location(module_name, path)
    if spec is None or spec.loader is None:
        raise RuntimeError(f"Unable to load module at {path}")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def expected_success_statuses(method: str) -> set[int]:
    if method == "get":
        return {200}
    if method == "post":
        return {200, 201}
    if method in {"put", "patch"}:
        return {200, 204}
    if method == "delete":
        return {200, 204}
    return {200}


def summarize_response(response: requests.Response) -> str:
    text = response.text.strip().replace("\n", " ")
    if len(text) > 220:
        text = text[:220] + "..."
    return text


def build_report(results: list[dict[str, Any]], failures: list[dict[str, Any]]) -> str:
    lines = [
        "# Scalar Prefill Validation",
        "",
        f"- Total operations: `{len(results)}`",
        f"- Failures: `{len(failures)}`",
        "",
        "## Results",
        "",
        "| Method | Path | Status | Result |",
        "| --- | --- | --- | --- |",
    ]
    for row in results:
        ok = "PASS" if row["ok"] else "FAIL"
        lines.append(f"| `{row['method'].upper()}` | `{row['path']}` | `{row['status']}` | {ok} |")

    if failures:
        lines.extend(["", "## Failure Details", ""])
        for row in failures:
            lines.extend(
                [
                    f"### `{row['method'].upper()} {row['path']}`",
                    "",
                    f"- Status: `{row['status']}`",
                    f"- URL: `{row['url']}`",
                    f"- Body: `{row['body']}`",
                    f"- Response: `{row['response']}`",
                    "",
                ]
            )

    return "\n".join(lines).strip() + "\n"


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Validate Scalar prefilled examples")
    parser.add_argument("--base-url", default="http://localhost:5000")
    parser.add_argument("--report", default=None, help="Optional markdown report output path")
    parser.add_argument("--max-failures", type=int, default=25)
    parser.add_argument("--timeout", type=float, default=25.0)
    return parser.parse_args()


def main() -> int:
    args = parse_args()

    gen = load_module(ROOT_DIR / "tooling" / "generate_openapi.py", "generate_openapi")
    seed = load_module(ROOT_DIR / "tooling" / "seed_scalar_examples.py", "seed_scalar_examples")

    operations: list[tuple[str, str]] = []
    rules = sorted(
        [rule for rule in app.url_map.iter_rules() if rule.endpoint != "static"],
        key=lambda rule: (rule.rule, rule.endpoint),
    )
    for rule in rules:
        path, _ = gen.normalize_path(rule.rule)
        methods = sorted(
            [method.lower() for method in rule.methods if method in gen.ROUTE_METHODS],
            key=gen.method_sort_key,
        )
        for method in methods:
            operations.append((method, path))

    results: list[dict[str, Any]] = []
    failures: list[dict[str, Any]] = []

    for index, (method, path) in enumerate(operations, start=1):
        if (method, path) in SKIP_OPERATIONS:
            results.append({
                "method": method,
                "path": path,
                "status": "skip",
                "ok": True,
                "url": args.base_url.rstrip("/") + gen.path_with_examples(path, method, {}),
                "body": None,
                "response": f"SKIP: {SKIP_OPERATIONS[(method, path)]}",
            })
            continue

        state = seed.create_seed_state(args.base_url)
        body_specs = gen.build_body_specs(state)

        request_path = gen.path_with_examples(path, method, state)
        body = None
        body_spec = None
        if method in {"post", "put", "patch", "delete"}:
            body_spec = gen.body_spec_for(method, path, body_specs, state)
            if body_spec is not None:
                body = body_spec.get("example")

        url = args.base_url.rstrip("/") + request_path
        if body_spec is not None and body_spec.get("content_type") == "multipart/form-data":
            multipart = gen.build_multipart_request(body_spec, state)
            if multipart is None:
                response = None
                status = "skip"
                ok = True
                results.append({
                    "method": method,
                    "path": path,
                    "status": status,
                    "ok": ok,
                    "url": url,
                    "body": body,
                    "response": "SKIP: multipart upload payload unavailable",
                })
                continue
            files, data = multipart
            response = requests.request(
                method.upper(),
                url,
                files=files,
                data=data,
                timeout=args.timeout,
            )
        else:
            response = requests.request(
                method.upper(),
                url,
                json=body,
                timeout=args.timeout,
            )
        expected = expected_success_statuses(method)
        ok = response.status_code in expected

        row = {
            "method": method,
            "path": path,
            "status": response.status_code,
            "ok": ok,
            "url": url,
            "body": body,
            "response": summarize_response(response),
        }
        results.append(row)

        if not ok:
            failures.append(row)
            if len(failures) >= args.max_failures:
                break

        if index % 20 == 0:
            print(f"[scalar-validate] checked {index}/{len(operations)}")

    print(f"[scalar-validate] total={len(results)} failures={len(failures)}")
    if failures:
        for fail in failures:
            print(
                f"[scalar-validate] FAIL {fail['method'].upper()} {fail['path']} "
                f"-> {fail['status']} {fail['response']}"
            )

    if args.report:
        report_path = Path(args.report)
        report_path.parent.mkdir(parents=True, exist_ok=True)
        report_path.write_text(build_report(results, failures), encoding="utf-8")
        print(f"[scalar-validate] report={report_path}")

    return 1 if failures else 0


if __name__ == "__main__":
    raise SystemExit(main())
