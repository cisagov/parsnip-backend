# Tooling

Dev-side utilities for the parsnip-backend API and its emitted IL.
Separated from `scripts/` to signal "developer tooling" rather than
in-process runtime code — nothing here runs inside the Flask app.

## `seed_from_protocol.py`

Seeds a running `parsnip-backend` instance from a protocol directory that
follows the intermediate-language layout (`config.json`, `enums.json`,
`bitfields.json`, `objects.json`, optionally split by scope). Reads each
file and POSTs the corresponding resources to the backend API. Useful for
rebuilding a canonical parser (for example, HART_IP) against a fresh DB.

```
python tooling/seed_from_protocol.py \
    --base-url http://localhost:5000 \
    --protocol-dir ../icsnpp-hart-ip/parsnip_files/intermediate_language
```

## `compare_il.py`

Canonical semantic diff for Parsnip IL directories. Normalizes field order,
conditional shapes, and scope ordering before diffing so that structurally
equivalent IL doesn't read as different. Exits `0` on match, `1` with a
bullet list of differences otherwise.

```
python tooling/compare_il.py <actual_root> <expected_root>
```

Used by `test/parsers/test_il_parity.py` as a regression gate against the
HART_IP baseline.
