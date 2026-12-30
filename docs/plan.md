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
| 1. Core loop | Order replay (one slice) → validation → a few features → baseline model saved as a file → decider with fixed thresholds → decisions file | Pipeline structure, data validation, same features in training and scoring | One command turns a slice of orders into decisions |
| 2. Real model | Time-based split, LightGBM, MLflow tracking, registry with `champion` replacing the model file | Experiment tracking, model versioning | Scoring uses whatever model is `champion` |
| 3. Running on its own | Orchestrator every 15 min, review queue, simulated reviewers, label simulator, retraining on matured labels | Orchestration, feedback loops, retraining | Replaying a month needs no manual steps |
| 4. Watching it | Monitoring (drift, scores, health), break-it tests | Monitoring, failure handling | An injected fault is noticed and handled |
| 5. Deployment | Docker Compose, then local Kubernetes, restarts and retries | Containers, infrastructure | Phase 3 result running on Kubernetes |
| 6. Extras | Rules engine, SHAP explanations, LLM summaries | Optional depth | Chosen by interest |

Current phase: **1**. Next step: shallow design pass on sections 4–8 (metrics, data, features,
model, serving), then Phase 1 tickets.

## Done

### 1. Project setup and data download
Status: Done

## Phase 1: core loop

*Tickets to be written after design pass 1.*
