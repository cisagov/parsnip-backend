# Scalar Testing In Practice

Scalar Try-It is now the primary test surface for API validation.

## Start Docs

```bash
./tooling/parsnip.sh backend-dev
```

This startup flow:
- starts API + DB
- seeds example records for valid path/body defaults
- generates `docs/openapi.json` with seeded defaults
- serves Scalar docs

Open:
- `http://127.0.0.1:8000/`

## How To Test In Scalar

1. Open any endpoint.
2. Click `Try it`.
3. Use the prefilled path parameters/body.
4. Execute.

Defaults are generated with:
- required fields populated
- optional fields omitted unless useful for clarity
- seeded IDs for association/path endpoints

## Notes

- Create endpoints use generated names to reduce collision risk.
- If you delete seeded records during testing, regenerate state by restarting docs.
- The full pytest/demo workflows remain available via `./tooling/run-tests.sh` and `./tooling/parsnip.sh demo`.
- To validate every prefilled operation automatically, run `./tooling/run-scalar-prefill-validation.sh`.
