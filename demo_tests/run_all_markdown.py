from __future__ import annotations

import os
import sys

from .markdown_demo import generate_full_demo_markdown


def main() -> int:
    base_url = os.getenv("BASE_URL", "http://localhost:5000")
    result = generate_full_demo_markdown(base_url=base_url)
    print(result.markdown_output, end="")
    return result.exit_code


if __name__ == "__main__":
    sys.exit(main())
