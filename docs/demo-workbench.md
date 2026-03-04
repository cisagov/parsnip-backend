# Demo Workbench

A browser-based smoke-test console for quickly verifying the API from inside the docs.

!!! info "When this is useful"
    Use this page when you want a fast functional check without running the full pytest suite.

## Before You Run

1. Start the API:

```bash
docker compose up -d --build
```

2. Serve docs locally:

```bash
PYTHONPATH=api mkdocs serve -f mkdocs.yml
```

3. Open `http://127.0.0.1:8000/demo-workbench/`.

!!! warning "CORS Requirement"
    The browser can only call the API if `CORS_ORIGINS` allows the docs origin.

    Example:

    ```bash
    CORS_ORIGINS=http://localhost:4200,http://127.0.0.1:8000,http://localhost:8000
    ```

## Interactive Runner

<div id="demo-workbench">
  <div class="controls">
    <div class="field">
      <label for="demo-api-base-url">API Base URL</label>
      <input id="demo-api-base-url" type="text" value="http://localhost:5000" />
    </div>
    <button id="demo-run-readonly" type="button">Run Read-Only Smoke Test</button>
    <button id="demo-run-write" type="button">Run Create/Delete Smoke Test</button>
    <button id="demo-clear-results" type="button" class="secondary">Clear Results</button>
  </div>
  <div id="demo-summary" class="demo-summary info"></div>
  <table>
    <thead>
      <tr>
        <th>Check</th>
        <th>Status</th>
        <th>Time</th>
        <th>Details</th>
      </tr>
    </thead>
    <tbody id="demo-results-body"></tbody>
  </table>
</div>

## What Each Mode Does

=== "Read-Only Smoke Test"

    Runs non-mutating checks:

    - `GET /health`
    - `GET /`
    - `GET /parsers`
    - `GET /enums`
    - `GET /bitfields`
    - `GET /objects`
    - `GET /switches`
    - `GET /dependencies`

=== "Create/Delete Smoke Test"

    Runs a minimal mutation lifecycle:

    - `POST /parsers` with a unique parser name
    - `GET /parsers/<parser_name>`
    - `DELETE /parsers/<parser_name>`
    - cleanup verification

## Full Demo Run (Terminal)

For the complete route walkthrough with request/response logs:

```bash
python3 -m demo_tests.run_all > docs/demo-results.md
```

See [Demo Results](demo-results.md).
