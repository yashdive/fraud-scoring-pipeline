# ML project template

Starter repo for each two-week project.

## Start a new project

1. Create a repo from this template on GitHub, clone it, open it in VS Code.
2. Days 1–2: write `docs/design.md` yourself. Ask Claude Code to critique it ("act as an ML system design interviewer and find the gaps"), not to write it.
3. Fill in the placeholders in `CLAUDE.md` (project description, stack, `make run`).
4. Write the tickets in `docs/plan.md`, each with acceptance criteria. Tag the core ML tickets `[me]`.
5. Fill in `make data` and `make run` in the `Makefile`, and add dependencies to `pyproject.toml`.
6. Build: `/clear`, then `/ticket 1`, and so on.

## Files

| File | Purpose |
| --- | --- |
| `CLAUDE.md` | Rules and pointers Claude Code reads every session |
| `.claude/commands/ticket.md` | The `/ticket <n>` command |
| `docs/design.md` | Current system design |
| `docs/plan.md` | Tickets and status |
| `docs/decisions/` | One record per hard-to-undo decision (copy `000-template.md`) |
| `docs/archive/` | Finished feature notes and old plans |
| `.github/` | PR template and CI (lint + tests) |

## After each project (retro)

Move improvements back into this template: new rules in `CLAUDE.md`, better commands, CI steps.
