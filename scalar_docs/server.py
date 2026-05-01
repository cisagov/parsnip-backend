#!/usr/bin/env python3
"""Run the Scalar documentation site for Parsnip."""

from __future__ import annotations

import argparse
from pathlib import Path

from flask import Flask, jsonify, redirect, render_template, send_file


ROOT_DIR = Path(__file__).resolve().parents[1]
DOCS_DIR = ROOT_DIR / "docs"
DEFAULT_OPENAPI_FILE = DOCS_DIR / "openapi.json"
TEMPLATES_DIR = ROOT_DIR / "scalar_docs" / "templates"
STATIC_DIR = ROOT_DIR / "scalar_docs" / "static"


def create_app(
    *,
    openapi_file: Path = DEFAULT_OPENAPI_FILE,
    api_base_url: str = "http://localhost:5000",
) -> Flask:
    app = Flask(
        __name__,
        template_folder=str(TEMPLATES_DIR),
        static_folder=str(STATIC_DIR),
        static_url_path="/assets",
    )
    app.config["OPENAPI_FILE"] = str(openapi_file)
    app.config["API_BASE_URL"] = api_base_url.rstrip("/")

    @app.route("/")
    def root():
        return render_template(
            "scalar_full.html",
            api_base_url=app.config["API_BASE_URL"],
        )

    @app.route("/reference")
    def reference_legacy():
        return redirect("/", code=302)

    @app.route("/workbench")
    def workbench_legacy():
        return redirect("/", code=302)

    @app.route("/guides/<path:_slug>")
    def guides_legacy(_slug: str):
        return redirect("/", code=302)

    @app.route("/openapi.json")
    def openapi_spec():
        openapi_path = Path(app.config["OPENAPI_FILE"])
        if not openapi_path.exists():
            return jsonify(
                {
                    "error": "openapi spec not found",
                    "hint": "Run tooling/generate_openapi.py to regenerate docs/openapi.json",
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
    parser.add_argument("--api-base-url", default="http://localhost:5000")
    parser.add_argument("--openapi", default=str(DEFAULT_OPENAPI_FILE))
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    app = create_app(
        openapi_file=Path(args.openapi),
        api_base_url=args.api_base_url,
    )
    app.run(host=args.host, port=args.port, debug=False)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

