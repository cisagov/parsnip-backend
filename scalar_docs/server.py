#!/usr/bin/env python3
"""Run the Scalar documentation site for Parsnip."""

from __future__ import annotations

import argparse
import re
from pathlib import Path

import markdown
from flask import Flask, abort, jsonify, render_template, request, send_file
from markupsafe import Markup


ROOT_DIR = Path(__file__).resolve().parents[1]
DOCS_DIR = ROOT_DIR / "docs"
DEFAULT_OPENAPI_FILE = DOCS_DIR / "openapi.json"
TEMPLATES_DIR = ROOT_DIR / "scalar_docs" / "templates"
STATIC_DIR = ROOT_DIR / "scalar_docs" / "static"


GUIDE_PAGES: dict[str, tuple[str, Path]] = {
    "overview": ("Overview", DOCS_DIR / "index.md"),
    "testing": ("Testing", DOCS_DIR / "testing.md"),
    "request-response-forms": (
        "Request / Response Forms",
        DOCS_DIR / "reference" / "request-response-forms.md",
    ),
    "route-index": ("Route Index", DOCS_DIR / "reference" / "blueprints.md"),
    "data-model": ("Data Model", DOCS_DIR / "reference" / "models.md"),
    "validation": ("Validation", DOCS_DIR / "reference" / "validators.md"),
    "api-contract-notes": ("API Contract Notes", DOCS_DIR / "reference" / "api-reference.md"),
    "test-results": ("Latest Test Results", DOCS_DIR / "test-results.md"),
    "demo-results-markdown": ("Latest Markdown Demo Results", DOCS_DIR / "demo-results-formatted.md"),
}


def _build_markdown_route_index() -> dict[Path, str]:
    index: dict[Path, str] = {}
    for slug, (_, path) in GUIDE_PAGES.items():
        index[path.resolve()] = slug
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
        slug = MD_ROUTE_INDEX.get(resolved)
        if not slug:
            return match.group(0)
        return f"[{label}](/guides/{slug})"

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


def nav_items() -> list[dict[str, str]]:
    return [
        {"href": "/", "label": "Home"},
        {"href": "/reference", "label": "API Reference"},
        {"href": "/workbench", "label": "Testing Workbench"},
        {"href": "/guides/api-contract-notes", "label": "API Contract Notes"},
        {"href": "/guides/request-response-forms", "label": "Request / Response"},
        {"href": "/guides/testing", "label": "Testing Guide"},
        {"href": "/guides/route-index", "label": "Route Index"},
        {"href": "/guides/data-model", "label": "Data Model"},
        {"href": "/guides/validation", "label": "Validation"},
        {"href": "/guides/test-results", "label": "Latest Test Results"},
        {"href": "/guides/demo-results-markdown", "label": "Latest Demo Results"},
    ]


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

    def _base_context() -> dict[str, object]:
        current_path = request.path
        return {
            "nav_items": nav_items(),
            "current_path": current_path,
            "runner_url": app.config["RUNNER_URL"],
            "api_base_url": app.config["API_BASE_URL"],
        }

    @app.route("/")
    def home():
        context = _base_context()
        context["overview_html"] = render_markdown_file(GUIDE_PAGES["overview"][1])
        return render_template("home.html", **context)

    @app.route("/reference")
    def reference():
        context = _base_context()
        return render_template("reference.html", **context)

    @app.route("/workbench")
    def workbench():
        context = _base_context()
        return render_template("workbench.html", **context)

    @app.route("/guides/<slug>")
    def guide(slug: str):
        page = GUIDE_PAGES.get(slug)
        if not page:
            abort(404)
        title, path = page
        context = _base_context()
        context["page_title"] = title
        context["page_html"] = render_markdown_file(path)
        return render_template("markdown_page.html", **context)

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
