# Scalar Testing Workbench

Run endpoint demos and pytest directly from the docs UI.

## Start

```bash
./scripts/parsnip.sh docs
```

Open:
- `http://127.0.0.1:8000/#testing-workbench`

## Selector Coverage

The selector includes:
- `demo:all`
- every endpoint in `demo_tests.demo_runner.ENDPOINTS`
- `checks:read_only_smoke`
- `checks:create_delete_smoke`
- `docs:format_output` (markdown-formatted full demo report, default)
- `pytest:full`
- every collected `pytest` node

## Behavior

- Runner service: `http://127.0.0.1:8765` by default
- API URL: `http://localhost:5000` by default
- Output panel renders markdown when a run reports `output_format=markdown`
- Run history entries are clickable and restore prior output

## Artifact Regeneration

Classic transcript:

```bash
python3 -m demo_tests.run_all > docs/demo-results.md
```

Markdown transcript:

```bash
python3 -m demo_tests.run_all_markdown > docs/demo-results-formatted.md
```
