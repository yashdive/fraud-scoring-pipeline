# Design: <Project name>

You write this during days 1–2, before any code. Answer each section the way you would in a 45-minute ML system design interview. Delete the prompts as you fill them in.

## 1. Problem

- Who uses this system, and what decision does it help them make?
- What happens today without it?

## 2. Requirements

- **Functional:** what the system must do.
- **Non-functional:** how fast (latency), how fresh the data must be, how much data or traffic, how often it runs.
- **Out of scope:** what this version will not do.

## 3. Metrics

- **Business metric:** what the user actually cares about.
- **Model metric (offline):** what you optimize and why it matches the business metric.
- **Guardrail metrics:** what must not get worse (latency, cost, false positives).

## 4. Data

- Sources, size, and how labels are obtained.
- How train, validation and test are split, and why.
- Leakage risks: what could let the model see the future or the answer.

## 5. Features

- Main feature groups and where each comes from.
- What must be computed the same way in training and serving.

## 6. Model

- Baseline (the simplest thing that could work).
- Main model and why.

## 7. Serving

- Batch or real-time, and why.
- How the model gets from training to serving.

## 8. Monitoring

- What you watch (inputs, predictions, latency, errors).
- What triggers an alert or retraining.

## 9. Failure modes

- What breaks, how you notice, what the system does when it happens.

## 10. At 100x scale

- What would break first, and what you would change.

## Open questions

- 
