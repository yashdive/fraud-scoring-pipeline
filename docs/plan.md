# Plan

One ticket = one branch = one PR. Tickets tagged `[me]` are implemented by me; Claude only sets
up stubs and failing tests for them.

Status values: To do · In progress · In review · Done

The first plan (template tickets for a nightly card-scoring job) is archived in
`docs/archive/plan-v0-template.md`. New tickets come from the design, one phase at a time.

## Phases

Every phase runs the whole pipeline end to end, crude at first and better each phase. Phases
set the build order only; the components are in `docs/design.md` section 3. After finishing a
phase, pick the next one by asking what most keeps the system from being real; this order is
the default.

| Phase | Adds or replaces | MLOps concept | Done when |
|---|---|---|---|
| 1. Core loop | Order replay (one slice) → validation → a few features → baseline model saved as a file → decider with fixed thresholds → decisions file. Data read and written through a small interface (load orders, save decisions) so phase 3 can swap files for Postgres | Pipeline structure, data validation, same features in training and scoring | One command turns a slice of orders into decisions |
| 2. Real model | Time-based split, LightGBM, MLflow tracking, registry with `champion` replacing the model file | Experiment tracking, model versioning | Scoring uses whatever model is `champion` |
| 3. Backend | Intake API (FastAPI), Postgres for orders and decisions, webhook to a fake merchant with retries, Docker Compose to run them together (decision 001) | APIs, storage, order states, idempotency, retries | A fake merchant sends orders through the API and gets each decision exactly once, even with injected duplicates and failures |
| 4. Running on its own | Orchestrator every 15 min, review queue, simulated reviewers, label simulator, retraining on matured labels, all on Postgres | Orchestration, feedback loops, retraining | Replaying a month needs no manual steps |
| 5. Watching it | Monitoring (drift, scores, health), break-it tests | Monitoring, failure handling | An injected fault is noticed and handled |
| 6. Deployment | Local Kubernetes, restarts and retries (Docker Compose arrives in phase 3) | Containers, infrastructure | Phase 4 result running on Kubernetes |
| 7. Extras | Rules engine, SHAP explanations | Optional depth | Chosen by interest |

Current phase: **1**. Next step: redo sections 1–2 with the ML engineer, MLOps and backend role
focus, then a shallow design pass on sections 4–8 (metrics, data and labels, features, model,
deployment), then Phase 1 tickets.

## Done

### 1. Project setup and data download
Status: Done

## Phase 1: core loop

*Tickets to be written after design pass 1.*
