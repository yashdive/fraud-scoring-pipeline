# Fraud decision pipeline

An end-to-end machine learning system that decides, for every online order, whether to
**release** it, **hold it for human review**, or **cancel** it, before the merchant ships
anything.

It is built as a learning project in ML system design and MLOps: data validation, shared
feature code, experiment tracking, a model registry, scheduled scoring, delayed labels,
retraining, monitoring and deployment on containers.

## The problem

The system plays the role of an order-level fraud-guarantee provider. Merchants send each order
after the payment is approved and wait for a decision before fulfilling it. If the provider
approves an order that turns out to be fraud, the provider pays the chargeback.

Fraud here means a purchase made with someone else's card. The label arrives late: the real
cardholder disputes the charge weeks after the purchase, and an order that was cancelled never
gets a label at all. Uncertain orders go to a review team, which works around the clock against
a response-time promise to merchants.

## Data

The [IEEE-CIS Fraud Detection](https://www.kaggle.com/competitions/ieee-fraud-detection) data:
about 590,000 labelled card transactions over about six months, with identity details (device,
browser, network) for some of them. Each transaction is treated as an order sent in for a
decision.

The parts of the world around the model are simulated, so the whole system can run on a laptop:

- **Incoming orders:** labelled transactions are replayed in time order, in 15-minute slices.
- **Reviewers:** a simulated reviewer sees the true label and is right with a configurable
  accuracy.
- **Labels:** chargebacks arrive after a random delay; cancelled orders never get a label.
- **Merchants:** decisions are written to a table that stands in for the merchant callback.

## Architecture

Two loops, joined by a model registry.

```
SCORING LOOP: every 15 minutes

  Orders ─► Validation ─► Rules ─► Features ─► Scorer ─► Decider ─► Decisions
                                                 ▲      (3 tiers)
                                                 │          │ middle tier
                                                 │          ▼
                                                 │     Review queue ─► Reviewers
                                                 │
                                          Model registry
                                           ("champion")
                                                 ▲
TRAINING LOOP                                    │
                                                 │
  Matured labels ─► Time-based split ─► Features ─► Train and evaluate ─► Promote if better

MONITORING: input drift, score shifts, model performance once labels arrive, pipeline health
```

**Scoring loop.** Each run takes the latest slice of orders, rejects malformed data before it
reaches the model, applies hand-written rules, builds features, scores each order with the
current `champion` model, and turns the score into a decision. Orders in the uncertain middle
tier go to the review queue, with per-order explanations of the score.

**Training loop.** Only orders whose labels have matured are used for training. Data is split
by time, so a model is always evaluated on orders that came after the ones it learned from. A
new model (the challenger) replaces the champion only if it does better.

**Monitoring.** Input drift and score shifts are visible immediately; real performance becomes
measurable as labels come back.

Three ideas hold the design together:

- **One feature code path.** Training and scoring use the same feature functions, so the model
  never sees features computed differently from how it learned them.
- **The registry is the only link between the loops.** Scoring loads whichever model is
  `champion`, never a file path, so models can be retrained and promoted without touching the
  scoring code.
- **Labels are late and incomplete.** Retraining, evaluation and monitoring all account for
  labels that arrive weeks later, and for cancelled orders that never get one.

The full design, with the reasoning and trade-offs, is in [docs/design.md](docs/design.md).
Decisions are recorded in [docs/decisions/](docs/decisions/).

## Tech stack

Python, pandas, Pandera (data validation), LightGBM, MLflow (tracking and model registry), a
workflow orchestrator for scheduled runs, Docker, and Kubernetes running locally.

## Getting started

Prerequisites:

- [conda](https://github.com/conda-forge/miniforge) (or any Python 3.12 environment)
- [Docker](https://www.docker.com/), to run the tests in a container
- A Kaggle account that has accepted the
  [competition rules](https://www.kaggle.com/competitions/ieee-fraud-detection/rules), with its
  API token in `~/.kaggle/` (`access_token` or `kaggle.json`)

```bash
conda create -n fraud python=3.12 pip
conda activate fraud

make setup   # install the package and dev tools
make data    # download the competition files into data/raw/ (about 1.3 GB)
make test    # run the tests
make lint    # lint and format check
```

`make data` does nothing if the files are already there. Run
`python -m fraud.download --force` to download them again.

To run the tests in Docker:

```bash
docker build -t fraud-scoring-pipeline .
docker run --rm fraud-scoring-pipeline
```

The system is built in phases, each one running the whole pipeline end to end; progress is
tracked in [docs/plan.md](docs/plan.md).

## Configuration

Settings live in `config/config.yaml`. Relative paths in it are resolved from the repo root. To
use another file, set `FRAUD_CONFIG=/path/to/config.yaml`.

## Repo layout

| Path | Contents |
| --- | --- |
| `src/fraud/` | Pipeline code |
| `tests/` | Tests |
| `config/` | Settings |
| `docs/` | Design, plan and decision records |
| `data/`, `models/` | Local only, never committed |
