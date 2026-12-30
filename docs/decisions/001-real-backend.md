# 001: Real backend for order intake and decision delivery

Status: Accepted (2026-12-30)

**Decision:** Orders enter through an intake API we serve, are stored in Postgres, and decisions
go back to merchants by webhook with retries. Built as its own phase after Phase 2.

**Considered:** files only (order replay reads CSV slices, decisions written to a file);
backend from Phase 1.

**Why:** the project shows backend development. Idempotency, retries and order states can only
be tested against real services, not a single script reading files.

**Trade-off accepted:** one more phase and three new dependencies (FastAPI, a Postgres driver,
Docker Compose earlier than planned). Phases 1–2 use files behind a small data interface so the
switch to Postgres changes only that interface.

**Revisit if:** the backend phase starts crowding out the ML and MLOps work.
