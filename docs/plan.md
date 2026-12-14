# Plan: Fraud detection with batch scoring

One ticket = one branch = one PR. Tickets tagged `[me]` are implemented by me; Claude only sets up stubs and failing tests for them.

Status values: To do · In progress · In review · Done

Data: IEEE-CIS Fraud Detection (Kaggle). Accept the competition rules on Kaggle first, and keep your `kaggle.json` in `~/.kaggle/`, never in the repo.

## Tickets

### 1. Project setup and data download
Status: In review

Make a fresh clone runnable in one command each for setup, data and tests.

Acceptance criteria:
- [ ] `make setup` installs everything on a fresh clone
- [ ] `make data` downloads the competition files into `data/raw/` using the Kaggle CLI
- [ ] `docker build .` succeeds and `make test` passes inside the container
- [ ] Smoke test replaced by a real test (for example, the data loader finds the files)

### 2. Data loading and validation
Status: To do

Load the transaction and identity tables, join them, and reject bad data before it reaches the model.

Acceptance criteria:
- [ ] Pandera schema for the joined table: required columns, types, value ranges
- [ ] Loading a file that breaks the schema fails with a clear error message naming the column
- [ ] Tests with one good and at least two bad small fixture files

### 3. [me] Time-based split and leakage check
Status: To do

Split by `TransactionDT` so the model is always tested on data from after its training period.

Acceptance criteria:
- [ ] Train / validation / test splits by time, with no overlap
- [ ] Test asserting every validation time is later than every training time (same for test vs validation)
- [ ] Split boundaries and the reason written in docs/design.md

### 4. Evaluation module
Status: To do

One place that computes every metric, so all models are compared the same way.

Acceptance criteria:
- [ ] PR-AUC
- [ ] Recall and precision at a review budget (top k% of transactions), with k from config
- [ ] Unit tests on tiny hand-made examples with known answers

### 5. Baseline logistic regression
Status: To do

The simplest model, run end to end, to set the bar.

Acceptance criteria:
- [ ] `make train-baseline` trains on train, evaluates on validation
- [ ] Parameters, metrics and the model are logged to MLflow
- [ ] Same seed gives the same metrics on two runs

### 6. [me] Feature engineering
Status: To do

Features that use only information available at the time of each transaction.

Acceptance criteria:
- [ ] Each feature is a function in `src/features/` with a test
- [ ] A test proving no feature uses future transactions
- [ ] Feature list and reasoning added to docs/design.md

### 7. LightGBM model with MLflow tracking
Status: To do

The main model, compared fairly against the baseline.

Acceptance criteria:
- [ ] Parameters, metrics, feature list and model logged to MLflow
- [ ] PR-AUC on validation reported next to the baseline's
- [ ] If it doesn't beat the baseline, the PR says why

### 8. Model registry and promotion
Status: To do

The scoring job always loads "the current best model" by name, never a file path.

Acceptance criteria:
- [ ] Best model registered in the MLflow registry
- [ ] `make promote` sets the `champion` alias on a chosen version
- [ ] A loader function returns the `champion` model; tested

### 9. Nightly batch scoring flow (Prefect)
Status: To do

Each night: validate the day's transactions, build features, score, and write results.

Acceptance criteria:
- [ ] Prefect flow runs: load day → validate → features → score with `champion` → write scores (Parquet)
- [ ] Uses the same feature code as training (ticket 6), not a copy
- [ ] Running the same day twice gives the same output and no duplicate rows
- [ ] `make run DAY=<n>` runs the flow for one day

### 10. [me] Threshold and review queue
Status: To do

Turn scores into a queue sized to how many cases reviewers can handle per day.

Acceptance criteria:
- [ ] Review budget in config; the queue holds exactly that many top-scored transactions
- [ ] Decision record `001-threshold-from-review-budget.md` written
- [ ] Recall at that budget reported on the test set

## Break-it tests (days 10–12)

- [ ] Change a column's type in a new day's file: validation must stop the run with a clear error
- [ ] Add a feature that peeks at future data: does the score jump? Does the leakage test catch it?
- [ ] Run the nightly flow twice for the same day: no duplicates
- [ ] Delete the `champion` alias: the flow fails clearly instead of scoring with nothing

## Retro notes (days 13–14)

- What went well:
- What went wrong:
- Claude Code mistakes to add to CLAUDE.md:
