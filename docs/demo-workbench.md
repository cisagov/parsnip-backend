# Demo Workbench

Run every API demo and every pytest case from inside the docs UI.

## One Command Start

Use the launcher script (recommended):

```bash
./scripts/run-docs-workbench.sh
```

What this script does:
- Starts Docker services (`api` + `db`) with docs-safe CORS origins
- Waits for API health (`GET /health`)
- Creates/updates a local venv for docs + demo + test dependencies
- Starts the local workbench runner service
- Serves MkDocs locally
- Cleans everything up on `Ctrl+C` (runner + Docker containers/volumes)

Then open:
- `http://127.0.0.1:8000/demo-workbench/`

## Interactive Runner

<div
  id="demo-workbench"
  data-default-runner-url="http://127.0.0.1:8765"
  data-default-api-base-url="http://localhost:5000"
>
  <div class="controls">
    <div class="field">
      <label for="demo-runner-url">Runner URL</label>
      <input id="demo-runner-url" type="text" value="http://127.0.0.1:8765" />
    </div>
    <div class="field">
      <label for="demo-api-base-url">API Base URL</label>
      <input id="demo-api-base-url" type="text" value="http://localhost:5000" />
    </div>
    <div class="field">
      <label for="demo-test-select">Test Selector</label>
      <select id="demo-test-select"></select>
    </div>
  </div>
  <div class="button-row">
    <button id="demo-refresh-tests" type="button">Reload Tests</button>
    <button id="demo-run-selected" type="button">Run Selected Test</button>
    <button id="demo-clear-results" type="button" class="secondary">Clear History</button>
  </div>
  <div id="demo-summary" class="demo-summary info"></div>

  <div class="panel history-panel">
    <h3>Run History</h3>
    <div class="history-scroll">
      <table>
        <thead>
          <tr>
            <th>Finished At</th>
            <th>Test</th>
            <th>Status</th>
            <th>Duration</th>
            <th>Exit</th>
          </tr>
        </thead>
        <tbody id="demo-results-body"></tbody>
      </table>
    </div>
  </div>

  <div class="panel output-panel-container">
    <h3 id="demo-output-title">Output Viewer</h3>
    <div id="demo-output" class="output-panel output-text">No run yet.</div>
  </div>
</div>

## What Is Included In The Selector

- Full demo suite (`demo:all`)
- Every endpoint demo from `demo_tests.demo_runner.ENDPOINTS`
- Read-only smoke checks
- Create/delete smoke checks
- Docs-formatted full demo output run (all endpoint demos, formatted for in-doc viewing)
- Full pytest run (`pytest -q`)
- Every collected individual pytest test node (`pytest --collect-only`)

## Notes

- The runner service executes test commands server-side and returns captured output to the page.
- Default selected run is `docs:format_output` (markdown-formatted full demo report).
- `docs:format_output` is emitted as markdown and rendered as markdown in the output panel.
- Click any row in `Run History` to view its output again.
- If pytest collection fails, the summary banner reports it and you can inspect runner output in `/tmp/parsnip-docs-workbench-runner.log`.

## Full Demo Artifacts

Regenerate classic transcript:

```bash
python3 -m demo_tests.run_all > docs/demo-results.md
```

Regenerate markdown-formatted transcript:

```bash
python3 -m demo_tests.run_all_markdown > docs/demo-results-formatted.md
```

See [Markdown Demo Results](demo-results-formatted.md). The classic transcript is kept as `docs/demo-results.md`.
