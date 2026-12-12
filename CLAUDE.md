# <Project name>

<One or two sentences: what this system does and for whom. Example: "Nightly batch job that scores card transactions for fraud and sends the riskiest ones to a review queue.">

## Where things are

- System design: `docs/design.md`. Read the relevant part before any change to how components fit together.
- Tickets and status: `docs/plan.md`
- Decisions: `docs/decisions/`. Follow them. If a task conflicts with a decision, stop and tell me instead of working around it.
- Code in `src/`, tests in `tests/`, config in `config/`
- `data/` and `models/` are local only and never committed

## Commands

- `make setup`: install dependencies
- `make test`: run tests
- `make lint`: lint and format check
- `make data`: download raw data
- `make run`: <fill in: what runs the system>

## Stack

<Fill in after the design doc. Example: Python 3.11, pandas, LightGBM, MLflow, Prefect, Pandera, Docker.>

## How we work

- One ticket per session. Always plan first and wait for my approval before editing files.
- Tickets tagged `[me]` are mine to implement. For those, only set up the branch, file stubs, function signatures and failing tests, then stop.
- Test first: write or update the test, see it fail, then write the code. A ticket is done when `make test` and `make lint` pass and every acceptance criterion is met.
- Touch only the files the ticket needs. No unrelated refactors.
- If the ticket or design is unclear or looks wrong, ask. Don't guess.
- Ask before adding a new dependency.
- Don't edit `docs/design.md` or `docs/decisions/` unless I ask. If your work changes the design, tell me what should change.

## Git rules

- Never commit to `main`. One branch per ticket: `feat/<ticket>-short-name` (or `fix/`, `test/`, `chore/`).
- Small commits with Conventional Commit messages: `feat:`, `fix:`, `test:`, `refactor:`, `docs:`, `chore:`.
- Never force-push. Never rebase a branch that's already pushed without asking.
- Never merge pull requests. I merge.
- Open PRs with `gh pr create`, filling in `.github/pull_request_template.md`.
- Never commit data, model files, `.env` or any secrets.

## Code style

- Python 3.11, type hints everywhere, docstrings on public functions.
- `ruff` for lint and format, `pytest` for tests.
- Paths, thresholds and settings live in config or environment variables, never hardcoded.
- No notebooks in `src/`. Notebooks go in `notebooks/` and are for exploration only.
- Set random seeds so runs are reproducible.

## Lessons learned

<!-- Add one line each time Claude makes a mistake worth not repeating. Keep this list short; merge or delete lines in the retro. -->
