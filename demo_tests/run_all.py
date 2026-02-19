from __future__ import annotations

import os
import sys
from datetime import datetime, timezone

from .demo_runner import ENDPOINTS, run_endpoint
from ._client import section, log


def main() -> int:
    base_url = os.getenv("BASE_URL", "http://localhost:5000")
    failures = []

    log("API Demo Results")
    log(f"Base URL: {base_url}")
    log(f"Run at: {datetime.now(timezone.utc).isoformat()}")

    for name in sorted(ENDPOINTS.keys()):
        section(f"Demo: {name}")
        try:
            run_endpoint(name, base_url=base_url)
        except Exception as exc:  # noqa: BLE001 - demo runner should continue
            log(f"ERROR in {name}: {exc}")
            failures.append((name, str(exc)))

    if failures:
        log("\nFailures:")
        for name, message in failures:
            log(f"- {name}: {message}")
        return 1

    log("\nAll demo endpoints completed successfully.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
