#!/usr/bin/env python3
"""Run the Scalar documentation site for Parsnip."""

from __future__ import annotations

import argparse
import re
from pathlib import Path

import markdown
from flask import Flask, jsonify, redirect, render_template, send_file
from markupsafe import Markup


ROOT_DIR = Path(__file__).resolve().parents[1]
DOCS_DIR = ROOT_DIR / "docs"
DEFAULT_OPENAPI_FILE = DOCS_DIR / "openapi.json"
TEMPLATES_DIR = ROOT_DIR / "scalar_docs" / "templates"
STATIC_DIR = ROOT_DIR / "scalar_docs" / "static"


EMBEDDED_DOC_SECTIONS: list[tuple[str, str, Path, bool]] = [
    ("quickstart", "Quickstart", DOCS_DIR / "index.md", False),
    ("testing-guide", "Testing Guide", DOCS_DIR / "testing.md", False),
    ("api-contract-notes", "API Contract Notes", DOCS_DIR / "reference" / "api-reference.md", False),
    ("request-response-forms", "Request / Response Forms", DOCS_DIR / "reference" / "request-response-forms.md", True),
    ("route-index", "Route Index", DOCS_DIR / "reference" / "blueprints.md", False),
    ("data-model", "Data Model", DOCS_DIR / "reference" / "models.md", False),
    ("validation", "Validation", DOCS_DIR / "reference" / "validators.md", False),
    ("demo-results", "Latest Demo Results (Markdown)", DOCS_DIR / "demo-results-formatted.md", False),
    ("test-results", "Latest Test Results", DOCS_DIR / "test-results.md", False),
]

LEGACY_GUIDE_ROUTES: dict[str, str] = {
    "api-contract-notes": "api-contract-notes",
    "request-response-forms": "request-response-forms",
    "testing": "testing-guide",
    "route-index": "route-index",
    "data-model": "data-model",
    "validation": "validation",
    "test-results": "test-results",
    "demo-results-markdown": "demo-results",
}


def _build_markdown_route_index() -> dict[Path, str]:
    index: dict[Path, str] = {}
    for section_id, _, path, _ in EMBEDDED_DOC_SECTIONS:
        index[path.resolve()] = section_id
    return index


MD_ROUTE_INDEX = _build_markdown_route_index()


def _rewrite_markdown_links(source_file: Path, text: str) -> str:
    def replace(match: re.Match[str]) -> str:
        label = match.group(1)
        target = match.group(2)

        if target.startswith("http://") or target.startswith("https://"):
            return match.group(0)
        if target.startswith("#"):
            return match.group(0)
        if not target.endswith(".md"):
            return match.group(0)

        resolved = (source_file.parent / target).resolve()
        section_id = MD_ROUTE_INDEX.get(resolved)
        if not section_id:
            return match.group(0)
        return f"[{label}](/#{section_id})"

    return re.sub(r"\[([^\]]+)\]\(([^)]+)\)", replace, text)


def render_markdown_file(path: Path) -> Markup:
    if not path.exists():
        return Markup("<p>Not found.</p>")

    source = path.read_text(encoding="utf-8")
    source = _rewrite_markdown_links(path, source)

    html = markdown.markdown(
        source,
        extensions=[
            "tables",
            "fenced_code",
            "admonition",
            "attr_list",
            "sane_lists",
            "toc",
        ],
    )
    return Markup(html)


def create_app(
    *,
    openapi_file: Path = DEFAULT_OPENAPI_FILE,
    runner_url: str = "http://127.0.0.1:8765",
    api_base_url: str = "http://localhost:5000",
) -> Flask:
    app = Flask(
        __name__,
        template_folder=str(TEMPLATES_DIR),
        static_folder=str(STATIC_DIR),
        static_url_path="/assets",
    )
    app.config["OPENAPI_FILE"] = str(openapi_file)
    app.config["RUNNER_URL"] = runner_url.rstrip("/")
    app.config["API_BASE_URL"] = api_base_url.rstrip("/")

    def _section_context() -> list[dict[str, object]]:
        sections: list[dict[str, object]] = []
        for section_id, title, path, default_open in EMBEDDED_DOC_SECTIONS:
            sections.append(
                {
                    "id": section_id,
                    "title": title,
                    "html": render_markdown_file(path),
                    "default_open": default_open,
                }
            )
        return sections

    @app.route("/")
    def root():
        return render_template(
            "scalar_site.html",
            runner_url=app.config["RUNNER_URL"],
            api_base_url=app.config["API_BASE_URL"],
            embedded_sections=_section_context(),
        )

    @app.route("/reference")
    def reference_legacy():
        return redirect("/#api-reference", code=302)

    @app.route("/workbench")
    def workbench_legacy():
        return redirect("/#testing-workbench", code=302)

    @app.route("/guides/<slug>")
    def guide_legacy(slug: str):
        anchor = LEGACY_GUIDE_ROUTES.get(slug)
        if not anchor:
            return redirect("/", code=302)
        return redirect(f"/#{anchor}", code=302)

    @app.route("/openapi.json")
    def openapi_spec():
        openapi_path = Path(app.config["OPENAPI_FILE"])
        if not openapi_path.exists():
            return jsonify(
                {
                    "error": "openapi spec not found",
                    "hint": "Run scripts/generate_openapi.py to regenerate docs/openapi.json",
                }
            ), 404
        return send_file(openapi_path, mimetype="application/json")

    @app.route("/health")
    def health():
        return jsonify({"status": "ok"})

    return app


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Serve Parsnip Scalar docs")
    parser.add_argument("--host", default="127.0.0.1")
    parser.add_argument("--port", type=int, default=8000)
    parser.add_argument("--runner-url", default="http://127.0.0.1:8765")
    parser.add_argument("--api-base-url", default="http://localhost:5000")
    parser.add_argument("--openapi", default=str(DEFAULT_OPENAPI_FILE))
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    app = create_app(
        openapi_file=Path(args.openapi),
        runner_url=args.runner_url,
        api_base_url=args.api_base_url,
    )
    app.run(host=args.host, port=args.port, debug=False)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
