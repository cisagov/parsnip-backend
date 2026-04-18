"""IL parity regression gate: emitted IL vs canonical HART-IP baseline.

Calls ``GET /parsers/{id}/generate_il`` for the seeded ``HART_IP`` parser,
extracts the returned zip, and runs ``scripts/compare_il.py`` against the
canonical baseline under ``icsnpp-hart-ip/parsnip_files/intermediate_language``.

The baseline is the "golden rubric" for backend emitter parity. Any diff
indicates the emitter has drifted from the shape the compiler was validated
against, so the test fails loudly on drift rather than quietly on partial
mismatch.

The test is skipped when the ``HART_IP`` parser isn't present so this file
never flips to hard failure on a fresh container — seed it via
``scripts/seed_from_protocol.py`` to activate the gate.
"""
import importlib.util
import io
import os
import tempfile
import zipfile
from pathlib import Path

import pytest
import requests

from ..utils import BASE_URL


BACKEND_ROOT = Path(__file__).resolve().parents[2]
PARSNIP_ROOT = BACKEND_ROOT.parent
COMPARE_SCRIPT = PARSNIP_ROOT / "tooling" / "compare_il.py"
DEFAULT_BASELINE = (
    PARSNIP_ROOT / "icsnpp-hart-ip" / "parsnip_files" / "intermediate_language"
)


def _load_compare_module():
    spec = importlib.util.spec_from_file_location("compare_il", COMPARE_SCRIPT)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def _find_parser_id_by_name(name):
    response = requests.get(f"{BASE_URL}/parsers")
    assert response.status_code == 200
    for parser in response.json().get("parsers", []):
        if parser.get("parser_name") == name:
            return parser.get("parser_id")
    return None


class TestIlParity:
    def test_hart_ip_baseline_semantic_diff_clean(self):
        baseline_env = os.environ.get("PARSNIP_IL_BASELINE")
        baseline_root = Path(baseline_env) if baseline_env else DEFAULT_BASELINE
        if not baseline_root.is_dir():
            pytest.skip(f"Baseline IL not found at {baseline_root}")

        parser_id = _find_parser_id_by_name("HART_IP")
        if parser_id is None:
            pytest.skip(
                "HART_IP parser not seeded — run scripts/seed_from_protocol.py "
                "to enable the IL parity gate"
            )

        response = requests.get(f"{BASE_URL}/parsers/{parser_id}/generate_il")
        assert response.status_code == 200, (
            f"generate_il returned {response.status_code}: {response.text[:500]}"
        )

        compare_il = _load_compare_module()
        with tempfile.TemporaryDirectory() as tmpdir:
            actual_root = Path(tmpdir)
            zipfile.ZipFile(io.BytesIO(response.content)).extractall(actual_root)
            diffs = compare_il.compare_dirs(actual_root, baseline_root)

        assert not diffs, (
            "IL semantic diff against HART_IP baseline found "
            f"{len(diffs)} differences:\n- " + "\n- ".join(diffs[:25])
        )
