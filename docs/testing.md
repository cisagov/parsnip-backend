# Testing

## One-command run (recommended)

```bash
./scripts/run-tests.sh
```

This will:
- build and start Docker containers
- create a local test venv at `.venv-test` if needed
- install test requirements
- run the full pytest suite
- shut down containers (set `KEEP_DOCKER=1` to keep them running)

## Manual run

1. Start services:
```bash
docker compose up -d --build
```

2. Create and activate a test venv:
```bash
python3 -m venv .venv-test
source .venv-test/bin/activate
```

3. Install test dependencies:
```bash
pip install -r test/requirements.txt
```

4. Run the tests:
```bash
pytest
```

5. Optional cleanup:
```bash
docker compose down -v
```
