#!/usr/bin/env python3
"""Build a static Scalar docs site snapshot."""

from __future__ import annotations

import argparse
import shutil
from pathlib import Path

from scalar_docs.server import GUIDE_PAGES, create_app


ROOT_DIR = Path(__file__).resolve().parents[1]
DEFAULT_OUTPUT_DIR = ROOT_DIR / "site"
DEFAULT_OPENAPI_FILE = ROOT_DIR / "docs" / "openapi.json"


def output_file_for_path(output_dir: Path, route_path: str) -> Path:
    normalized = route_path.strip("/")
    if not normalized:
        return output_dir / "index.html"
    return output_dir / normalized / "index.html"


def write_page(output_dir: Path, route_path: str, content: bytes) -> None:
    destination = output_file_for_path(output_dir, route_path)
    destination.parent.mkdir(parents=True, exist_ok=True)
    destination.write_bytes(content)


def build_static_site(
    *,
    output_dir: Path,
    openapi_file: Path,
    runner_url: str,
    api_base_url: str,
) -> None:
    if output_dir.exists():
        shutil.rmtree(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)

    app = create_app(
        openapi_file=openapi_file,
        runner_url=runner_url,
        api_base_url=api_base_url,
    )

    routes = ["/", "/reference", "/workbench"]
    routes.extend(f"/guides/{slug}" for slug in GUIDE_PAGES)

    with app.test_client() as client:
        for route in routes:
            response = client.get(route)
            if response.status_code != 200:
                raise RuntimeError(f"Failed to render {route}: HTTP {response.status_code}")
            write_page(output_dir, route, response.data)

    static_src = Path(app.static_folder or "")
    static_dst = output_dir / "assets"
    shutil.copytree(static_src, static_dst, dirs_exist_ok=True)

    if not openapi_file.exists():
        raise RuntimeError(f"OpenAPI file not found: {openapi_file}")
    shutil.copy2(openapi_file, output_dir / "openapi.json")


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Build static Scalar docs snapshot")
    parser.add_argument("--output", default=str(DEFAULT_OUTPUT_DIR))
    parser.add_argument("--openapi", default=str(DEFAULT_OPENAPI_FILE))
    parser.add_argument("--runner-url", default="http://127.0.0.1:8765")
    parser.add_argument("--api-base-url", default="http://localhost:5000")
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    build_static_site(
        output_dir=Path(args.output),
        openapi_file=Path(args.openapi),
        runner_url=args.runner_url,
        api_base_url=args.api_base_url,
    )
    print(f"Built Scalar docs site: {args.output}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
