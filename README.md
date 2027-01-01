# MLOps Model Monitoring Platform

[![CI](https://github.com/Deepak-vem/mlops-model-monitoring-platform/actions/workflows/ci.yml/badge.svg)](https://github.com/Deepak-vem/mlops-model-monitoring-platform/actions/workflows/ci.yml)
[![Python](https://img.shields.io/badge/python-3.10%20%7C%203.11%20%7C%203.12-blue.svg)](https://www.python.org/)
[![License: MIT](https://img.shields.io/badge/license-MIT-green.svg)](LICENSE)
[![No API keys](https://img.shields.io/badge/API%20keys-not%20required-brightgreen.svg)](#quick-start)

Data-quality checks, PSI drift detection and alerting for production ML features — no heavyweight stack required.

Built by **Deepak Vemula** (AI/ML · Generative AI · Agentic AI Engineer) as a production-style portfolio project. The core is intentionally dependency-light: anyone can clone it and run the demo, CLI, HTTP API and full test suite on Windows, macOS or Linux **without API keys, secrets, or paid services**.

![Terminal preview](docs/assets/overview.svg)

## Why this exists
- Gate model promotion on feature-drift thresholds
- Run nightly drift checks over prediction/feature exports
- Detect upstream data-quality regressions early

## Features
- Population Stability Index (PSI) drift detection per feature
- Missing-data quality checks with configurable thresholds
- Stable / moderate / significant drift classification
- Multi-feature dataset reports with overall health status
- Alert generation suitable for CI gates or scheduled jobs
- CLI, stdlib HTTP API, Docker, structured logging, no API keys

## Architecture
```mermaid
flowchart LR
    N0["Reference data"] --> N1
    N1["Current data"] --> N2
    N2["Quality checks"] --> N3
    N3["PSI drift scoring"] --> N4
    N4["Severity classification"] --> N5
    N5["Alerts / report"]
```

Layered design: a pure, deterministic **core** (`src/model_monitoring/core.py`), a validated **service layer** (`service.py`), and thin adapters for **CLI** (`cli.py`) and **HTTP** (`api.py`, stdlib only). Configuration (`config.py`) and structured JSON logging (`logging_config.py`) are shared by every entry point. See [docs/architecture.md](docs/architecture.md) and [docs/api.md](docs/api.md).

## Quick start

### Windows (PowerShell)
```powershell
git clone https://github.com/Deepak-vem/mlops-model-monitoring-platform.git
Set-Location mlops-model-monitoring-platform
py -3 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -e .
mlops-model-monitoring-platform demo
python -m unittest discover -s tests -v
```
If PowerShell blocks activation, run `Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass` in that terminal, then activate again. Activation is optional: `py -3 demo.py` also works.

### macOS / Linux
```bash
git clone https://github.com/Deepak-vem/mlops-model-monitoring-platform.git
cd mlops-model-monitoring-platform
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -e .
mlops-model-monitoring-platform demo
python -m unittest discover -s tests -v
```
On Debian/Ubuntu, if `venv` is unavailable: `sudo apt install python3-venv`, then repeat.

## CLI usage
```bash
mlops-model-monitoring-platform health                                   # service health (JSON)
mlops-model-monitoring-platform demo                                     # built-in sample payload
mlops-model-monitoring-platform run --input examples/sample_input.json   # run your own JSON payload
mlops-model-monitoring-platform run --input examples/sample_input.json --output result.json
mlops-model-monitoring-platform serve --host 127.0.0.1 --port 8000       # HTTP API server
python -m model_monitoring health                          # module entry point (same CLI)
```

## HTTP API
Start the server with `mlops-model-monitoring-platform serve --port 8000`, then:

```bash
curl http://127.0.0.1:8000/health
curl -X POST http://127.0.0.1:8000/api/run \
  -H "Content-Type: application/json" \
  --data @examples/sample_input.json
```

| Endpoint | Method | Description |
|---|---|---|
| `/health` | GET | Liveness + service name/version |
| `/api/info` | GET | Service metadata and endpoint list |
| `/api/run` | POST | Run a JSON payload (see `examples/sample_input.json`) |

Errors are structured JSON with proper status codes (`400` validation/invalid JSON, `404` unknown route, `413` payload too large). Full contract: [docs/api.md](docs/api.md).

## Docker
```bash
docker build -t mlops-model-monitoring-platform .
docker run --rm -p 8000:8000 mlops-model-monitoring-platform
# or
docker compose up --build
curl http://127.0.0.1:8000/health
```
The image runs as a non-root user and includes a healthcheck.

## Configuration
Defaults can be overridden by a JSON config file (`serve --config config.json`) or environment variables (see [.env.example](.env.example)):

| Setting | Environment variable | Default |
|---|---|---|
| Host | `MLOPS_MODEL_MONITORING_PLATFORM_HOST` | `127.0.0.1` |
| Port | `MLOPS_MODEL_MONITORING_PLATFORM_PORT` | `8000` |
| Log level | `MLOPS_MODEL_MONITORING_PLATFORM_LOG_LEVEL` | `INFO` |
| Max payload bytes | `MLOPS_MODEL_MONITORING_PLATFORM_MAX_PAYLOAD_BYTES` | `1000000` |

## Examples & sample data
- [`examples/sample_input.json`](examples/sample_input.json) — ready-to-run payload for CLI and API
- [`examples/README.md`](examples/README.md) — how to adapt the sample to your data

## Testing & CI
```bash
python -m unittest discover -s tests -v
```
GitHub Actions runs the demo, CLI smoke test and full test suite on **Windows, macOS and Linux** with Python **3.10, 3.11 and 3.12**, plus a Docker image build, on every push and pull request. See [`.github/workflows/ci.yml`](.github/workflows/ci.yml).

## Project structure
```text
mlops-model-monitoring-platform/
├── src/model_monitoring/
│   ├── core.py            # pure domain logic
│   ├── service.py         # validated service layer
│   ├── cli.py             # command-line interface
│   ├── api.py             # stdlib HTTP API
│   ├── config.py          # env/JSON configuration
│   └── logging_config.py  # structured JSON logging
├── examples/              # sample payload + guide
├── docs/                  # architecture, API contract, assets
├── tests/                 # unit + CLI + HTTP integration tests
├── Dockerfile / docker-compose.yml
├── .github/workflows/ci.yml
└── pyproject.toml
```

## Design decisions
- **Deterministic core, provider adapters at the edge** — behaviour is reproducible and unit-testable without network calls; swap in LLM/vector/cloud providers behind the service layer.
- **Stdlib-first** — zero runtime dependencies means clone-and-run works everywhere; optional extras are declared in `pyproject.toml`.
- **Structured errors and logs** — validation failures, HTTP errors and JSON log lines are machine-readable for real operations.
- **No secrets or fabricated metrics** — sample data is illustrative and clearly labelled.

## Roadmap
- Provider adapters (LLM, vector DB, cloud) behind the existing service interface
- OpenAPI/FastAPI adapter option for typed schemas and auth
- Persistence and queue-backed async execution examples
- Benchmarks and load-test scripts

## GitHub topics
`mlops`, `model-monitoring`, `data-drift`, `psi`, `data-quality`, `python`

## Contributing & security
See [CONTRIBUTING.md](CONTRIBUTING.md) and [SECURITY.md](SECURITY.md). Changes are tracked in [CHANGELOG.md](CHANGELOG.md).

## License
MIT. See [LICENSE](LICENSE).
