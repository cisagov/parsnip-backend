# Testing

**One-command run (recommended)**
```bash
./scripts/run-tests.sh
```

This will:
- Build and start Docker containers
- Create a local test venv (`.venv-test` or `.venv-test-local`)
- Install test requirements from `test/requirements.txt`
- Run the full pytest suite
- Shut down containers (unless `KEEP_DOCKER=1`)

**Keep containers for inspection**
```bash
KEEP_DOCKER=1 ./scripts/run-tests.sh
```

**Capture a proof run**
```bash
set -o pipefail
KEEP_DOCKER=1 ./scripts/run-tests.sh | tee docs/test-results.md
```

**Manual run**
```bash
docker compose up -d --build
python3 -m venv .venv-test
source .venv-test/bin/activate
pip install -r test/requirements.txt
pytest
```

**API demo run (exercise docx endpoints)**
```bash
./scripts/run-demo.sh
```

This script:
- Starts Docker Compose
- Runs a full API interaction demo across docx endpoints
- Prints request/response pairs plus verification GETs for each call
- Captures output to `docs/demo-results.md` by default
- Cleans up by removing containers and volumes (unless `KEEP_DOCKER=1`)

Override the demo output location:
```bash
DEMO_OUTPUT_FILE=docs/demo-results.txt ./scripts/run-demo.sh
```

Run a single endpoint demo (examples):
```bash
python3 -m demo_tests.endpoint_parsers_root
BASE_URL=http://localhost:5000 python3 -m demo_tests.endpoint_enums_root
```

Run the docs workbench (recommended):
```bash
./scripts/run-docs-workbench.sh
```

Then open:
- `http://127.0.0.1:8000/demo-workbench/`

This includes selectors for:
- full demo suite
- every endpoint demo
- smoke checks
- docs-formatting demo output
- full pytest run
- every collected individual pytest case

**Inspect Docker logs**
```bash
docker compose logs --tail=200 api
docker compose logs --tail=200 db
```

**Cleanup**
```bash
docker compose down -v
```

**Proof output**
The latest full-suite output is stored in `docs/test-results.md`.
