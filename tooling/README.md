# Tooling

Dev-side utilities for the parsnip-backend API and its emitted IL —
everything that runs *around* the Flask app rather than inside it. This
includes runners (`run-tests.sh`, `run-demo.sh`, `parsnip.sh`), API/IL
generators (`generate_openapi.py`, `seed_from_protocol.py`), validators
(`validate_scalar_prefills.py`, `audit_openapi_consistency.py`), and
diffing (`compare_il.py`).

## Seeders

- `seed_from_protocol.py` — seeds a running backend from an IL directory
  layout (`config.json` + per-scope `enums.json`/`bitfields.json`/...).
  Useful for rebuilding the HART_IP golden parser against a fresh DB.

  ```
  python tooling/seed_from_protocol.py \
      --base-url http://localhost:5000 \
      --protocol-dir ../icsnpp-hart-ip/parsnip_files/intermediate_language
  ```

- `seed_scalar_examples.py` — seeds sampled response examples for Scalar
  docs so the "try-it" panel has realistic prefilled IDs.

## Docs + OpenAPI

- `generate_openapi.py` — dumps the current OpenAPI spec to
  `docs/openapi.json`, with per-route metadata for Scalar.
- `build-scalar-docs.sh` — end-to-end build of the Scalar docs site.
- `run-docs-workbench.sh` — docs-dev workbench (seed + regenerate + serve).
- `audit_openapi_consistency.py` — checks that every route has schema
  coverage and that declared schemas are actually referenced.
- `validate_scalar_prefills.py` — validates every prefilled Scalar
  operation against the running API.
- `run-scalar-prefill-validation.sh` — wrapper around the validator.

## Parity + runners

- `compare_il.py` — canonical semantic diff for Parsnip IL directories.
  Normalizes field order, conditional shapes, and scope ordering so
  structurally equivalent IL doesn't read as different. The cross-boundary
  regression gate that exercises it against the HART_IP baseline lives at
  the parsnip/ superproject level: `../tooling/il_parity_check.py`.
- `parsnip.sh` — umbrella command (`backend-dev`, `backend-prod`,
  `demo`, etc.).
- `run-tests.sh` — full backend test suite runner.
- `run-demo.sh`, `run-demo-markdown.sh` — demo artifact regeneration.
