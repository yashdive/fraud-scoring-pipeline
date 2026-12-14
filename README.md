# Fraud scoring pipeline

A nightly batch job that scores card transactions for fraud and sends the riskiest ones to a
review queue sized to what reviewers can handle each day.

It is built on the [IEEE-CIS Fraud Detection](https://www.kaggle.com/competitions/ieee-fraud-detection)
data: about 590,000 labeled card transactions, with optional identity details (device, browser,
network) for some of them.

## How it works

Each night the pipeline:

1. **Loads** the day's transactions and joins them with their identity records.
2. **Validates** them against a schema, and stops with a clear error if the data is malformed.
3. **Builds features** using only information available at the time of each transaction.
4. **Scores** them with the current `champion` model from the MLflow model registry.
5. **Writes** the scores and the review queue to Parquet.

Models are trained and evaluated on time-based splits, so they are always tested on transactions
that happened after their training period.

> **Status:** project setup and data download are in place; the pipeline steps above are being
> built.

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
