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

**Demo scripts**
Demo scripts in `demo_tests/` target legacy endpoints and are not maintained for the docx surface.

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
