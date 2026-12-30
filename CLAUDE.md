# Fraud decision pipeline

Batch pipeline for an order-level fraud-guarantee provider: every 15 minutes it scores online
orders before fulfillment and decides release, hold for review, or cancel. Built as a learning
project for ML system design and MLOps, on the IEEE-CIS Fraud Detection data.

## Where things are

- System design: `docs/design.md` (section 3 is the architecture). Read the relevant part before any change to how components fit together.
- Phases, tickets and status: `docs/plan.md`
- Decisions: `docs/decisions/`. Follow them. If a task conflicts with a decision, stop and tell me instead of working around it.
- Code in `src/`, tests in `tests/`, config in `config/`
- `data/` and `models/` are local only and never committed

## Commands

- `make setup`: install dependencies
- `make test`: run tests
- `make lint`: lint and format check
- `make data`: download raw data
- `make run`: not built yet (Phase 1)

## Stack

Now: Python 3.12, PyYAML, Kaggle CLI, pytest, ruff, Docker.
Planned (added when a ticket needs it, ask first): pandas, Pandera, LightGBM, MLflow, Prefect,
Kubernetes via kind or minikube.

## How we work

My goal is to learn coding, ML system design and MLOps infrastructure. Optimize for that, not
for finishing fast.

Each session has one mode. I name it at the start; if I don't, ask.

- **Design:** you interview, I decide. One or two questions at a time; teach the concept when
  I'm missing it. Stay shallow: a few lines per section, qualitative choices, no calculations
  unless a component can't be built without them (offer a placeholder and mark it open).
  After I confirm the wording, record decisions in `docs/design.md` and `docs/decisions/`.
  No code.
- **Build:** one ticket. Plan first and wait for my approval before editing files. Test first:
  write or update the test, see it fail, then write the code. Explain new tools (Docker,
  MLflow, Prefect, Kubernetes) as we use them. For `[me]` tickets, only set up the branch,
  file stubs, function signatures and failing tests, then stop; review my code when I ask.
- **Learn:** explain a concept with a small example from this project. No file edits.

Phases: the system is built in phases (see `docs/plan.md`). Only the current phase gets
designed in detail or ticketed. If I drift into a later phase, point it out. Phases change the
build order, not the architecture; an architecture change needs a decision record.

Rules for every mode:
- A ticket is done when `make test` and `make lint` pass and every acceptance criterion is met.
- Touch only the files the ticket needs. No unrelated refactors.
- If the ticket or design is unclear or looks wrong, ask. Don't guess.
- Ask before adding a new dependency.
- Edit `docs/design.md` or `docs/decisions/` only to record what I decided, after I confirm.
  If your work changes the design, tell me what should change.

## Git rules

- Never commit to `main`. One branch per ticket: `feat/<ticket>-short-name` (or `fix/`, `test/`, `chore/`).
- Small commits with Conventional Commit messages: `feat:`, `fix:`, `test:`, `refactor:`, `docs:`, `chore:`.
- Never force-push. Never rebase a branch that's already pushed without asking.
- Never merge pull requests. I merge.
- Open PRs with `gh pr create`, filling in `.github/pull_request_template.md`.
- Never commit data, model files, `.env` or any secrets.

## Code style

- Python 3.12, type hints everywhere, docstrings on public functions.
- `ruff` for lint and format, `pytest` for tests.
- Paths, thresholds and settings live in config or environment variables, never hardcoded.
- No notebooks in `src/`. Notebooks go in `notebooks/` and are for exploration only.
- Set random seeds so runs are reproducible.

## Lessons learned

<!-- Add one line each time Claude makes a mistake worth not repeating. Keep this list short; merge or delete lines in the retro. -->
