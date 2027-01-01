# Architecture — MLOps Model Monitoring Platform

## Overview
Data-quality checks, PSI drift detection and alerting for production ML features — no heavyweight stack required.

Pipeline: Reference data → Current data → Quality checks → PSI drift scoring → Severity classification → Alerts / report.

## Layers
| Layer | Module | Responsibility |
|---|---|---|
| Core | `src/model_monitoring/core.py` | Pure, deterministic domain logic. No I/O, no network, no globals. |
| Service | `src/model_monitoring/service.py` | Input validation, orchestration, aggregate reporting, structured errors. |
| CLI adapter | `src/model_monitoring/cli.py` | `health` / `demo` / `run` / `serve` commands, JSON file/stdin/stdout. |
| HTTP adapter | `src/model_monitoring/api.py` | Stdlib `ThreadingHTTPServer`; `/health`, `/api/info`, `/api/run`. |
| Cross-cutting | `config.py`, `logging_config.py` | Env/JSON configuration with validation; JSON structured logs to stderr. |

## Request flow
1. Adapter (CLI or HTTP) parses JSON and enforces size/shape limits.
2. Service layer validates every field and raises `ValidationError` with a precise message.
3. Core functions compute the result deterministically.
4. Adapter serialises a structured JSON response; failures map to CLI exit code 2 or HTTP 400/404/413/500.

## Extension points
- **Providers:** add LLM, embedding, vector-store, or cloud adapters behind the service layer; the core and tests stay unchanged.
- **Web framework:** replace `api.py` with FastAPI/Flask for OpenAPI, auth and async throughput.
- **Persistence/queues:** wrap `run_payload` in a worker (Celery/RQ/SQS) for batch or scheduled execution.
- **Observability:** JSON logs are ready for CloudWatch, Datadog, Loki, or ELK ingestion.

## Non-goals
No bundled secrets, no paid-service dependency, and no fabricated benchmark
claims. Sample data is illustrative.
