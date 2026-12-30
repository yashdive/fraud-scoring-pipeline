# Design: Fraud decisions for online orders

Living document, revised in several passes. Each section records decisions made so far; prompts
in *italics* are still open. Pass 1 in progress.

## 1. Problem

**Who we are:** an order-level fraud-guarantee provider for online merchants (like Signifyd or
Riskified). Merchants send us each order after the payment is approved and **do not fulfill it
until we decide**. If we approve an order that turns out to be fraud, **we pay the chargeback**.

**Fraud here** means a purchase made with someone else's card details. The label arrives late:
the real cardholder disputes the charge (a chargeback) weeks after the purchase.

**Decision supported:** for each order, one of **release**, **hold for review**, or **cancel**.

**Users:** our fraud review team (works the held orders) and our merchants (fulfill or cancel on
our decision).

**Without it:** merchants either ship everything and absorb fraud losses and chargeback penalties
from the card networks, or try to check orders by hand and can't keep up.

**Why this design:** people decide the uncertain cases before anything irreversible happens, and
under the guarantee every fraud we approve is our own loss.

**Data assumption:** IEEE-CIS comes from Vesta, a provider that decided at payment time. We treat
each transaction as an order a merchant sends us before fulfillment. The columns (device, email,
addresses) are what an order-level provider sees.

## 2. Requirements

**Functional (decided):**
- A **batch** pipeline, run on a schedule, decides on orders **before fulfillment**.
- **Three tiers** from one model score: **cancel** (high), **review** (middle), **release** (low).
  Thresholds are set in Metrics (section 4).
- **Response-time promise (SLA) to merchants:** 4 hours for instant-delivery products. Gift cards
  and similar are bought for near-term use (a flight, a sale ending soon); 4 hours keeps that
  possible, longer loses customers. Physical goods get a longer SLA (*value open*).
- Which `ProductCD` values count as instant delivery is an **assumption kept in config**: the
  data has no delivery-type column and Vesta never defined `ProductCD`.
- **Reviewers work around the clock**, so the SLA holds at any hour. (Considered: review shifts
  with orders waiting overnight; rejected because it breaks the 4-hour SLA.)
- **Timeout:** an order still unreviewed when its SLA runs out (for example during a backlog) is
  **cancelled (fail-closed)**. Default chosen because delivered digital goods can't be recovered;
  to be checked against real costs in Metrics.

**Non-functional (decided):**
- **Volume:** about 590,000 orders over about 182 days, so about 3,250 a day or **135 an hour on
  average**. Peak hours are higher; size from the hour-of-day pattern in `TransactionDT` (*to
  measure*).
- **Run frequency: every 15 minutes** (96 runs a day, about 34 orders per run on average).
  Worst-case time left for review under the 4-hour SLA: 4 h − 15 min wait − runtime ≈ **3 h 40 min**.
  Trade-off: more review time versus more runs to operate. Hourly leaves about 2 h 55 min;
  every 5 minutes gains only 10 more minutes for 3× the runs (288 a day).
- **Review load:** only the middle band is reviewed. At about 4% of orders that is about 5–6 an
  hour on average; at about 5 minutes each, **one reviewer on duty at all times** (about 4–5
  full-time people) covers it. Exact band size comes from Metrics.

*Data freshness (open).*

**Scope (decided).** Filter: does it show MLOps, system design, production monitoring or
robustness? If not, simulate or leave out.

| Piece | Status | How |
|---|---|---|
| Order intake | Build (simulated source) | Replay labelled IEEE-CIS rows in time order, in 15-minute slices, as if merchants sent them. Kaggle's test set has no labels, so live orders come from the later months of the training file. Synthetic or deliberately broken data only for robustness tests. |
| Decision delivery | Build (simulated target) | Write release / review / cancel decisions to a table or file standing in for the merchant callback. |
| Reviewer tool | Queue built, UI out | The review queue is data. Reviewer decisions are simulated: the "reviewer" sees the true label and is right with a configurable accuracy (for example 95%). |
| Label feedback | Build (simulated timeline) | Fraud labels arrive after a random delay (for example 5–60 days); legitimate labels become final at day 120 (Vesta's rule). **Cancelled orders never get a label** (censored), though the simulation keeps the answer key to measure the effect. Delay distribution is an assumption, kept in config. |
| Retraining and promotion | Build | Train on orders with matured labels only; compare challenger with champion on matured labels; promote through the MLflow model registry. |
| Monitoring | Build | Input drift and score distribution right away; real performance once labels mature; pipeline health. Exercised by replaying months of orders plus injected faults. |
| Rules engine | Build (design open) | Hand-written rules before the model. Design to be researched later. |
| Explanations for reviewers | Build | Per-order feature contributions from the model (SHAP). An LLM may turn them into a readable sentence but never invents the reasons. |
| Deployment | Build, local | Docker, plus Kubernetes running locally (`kind` or `minikube`): pipeline as a scheduled job, MLflow as a service. Must show handling of production failures (restarts, retries). Real cloud out of scope for this version. Kubernetes is for demonstrating the skill, not needed at 135 orders an hour. |
| Money side (billing, guarantee payouts, disputes) | Out | Not ML-related. |
| Real-time scoring | Out | Decided in section 1. |

*Open for the Data section: 182 days of data versus a 120-day label window leaves little room for
train, replay and label maturity; simulated time will likely need compressing.*

*Open for planning: nearly everything is Build. Build in phases (core loop first, then Kubernetes,
then explanations) when turning this into tickets.*

*Out of scope (open).*

## 3. Architecture

Two loops joined by a model registry. The build order lives in `docs/plan.md` (Phases); this
section only says what the parts are and how they connect.

```
SCORING LOOP: every 15 minutes, run by the orchestrator

  Order  ─► Validation ─► Rules  ─► Features ─► Scorer ─► Decider ─► Decisions
  replay    (bad data     engine    (shared       ▲      (3 tiers)    store
            stops run)              code)         │          │          ▲  │
                                                  │          ▼ review   │  │
                                                  │     Review queue ───┘  │
                                                  │     + explanations     │
                                                  │     (simulated         │
                                                  │      reviewers)        │
                                                  │                        │
                                           Model registry                  │
                                            ("champion")                   │
                                                  ▲                        │
TRAINING LOOP: on demand, later scheduled         │                        ▼
                                                  │                 released orders
  Matured ◄── Label simulator ◄───────────────────┼────────────────────────┘
  labels      (chargebacks arrive late;           │
     │         cancelled orders get no label)     │
     ▼                                            │
  Time-based ─► Features ─► Train + ─► Register challenger,
  split         (shared     evaluate   promote to champion if better
                code)

MONITORING: reads inputs, scores, decisions, labels and run logs.
Watches input drift, score shifts, real performance once labels mature, pipeline health.
```

Key ideas:
- **Features are one piece of code used by both loops.** Computing them differently in training
  and scoring (training/serving skew) breaks the model silently.
- **The registry is the only link between the loops.** The scorer loads whatever is `champion`,
  never a file path, so retraining and scoring change independently.
- **Labels come back late and only for released orders.** That delay and gap are what the
  feedback loop, retraining and monitoring are built around.

## 4. Metrics

- **Business metric:** what the user actually cares about.
- **Model metric (offline):** what you optimize and why it matches the business metric.
- **Guardrail metrics:** what must not get worse (latency, cost, false positives).

## 5. Data

- Sources, size, and how labels are obtained.
- How train, validation and test are split, and why.
- Leakage risks: what could let the model see the future or the answer.

**Label maturity (decided):** an order counts as labelled for training once enough time has
passed for most of its chargebacks to have arrived. The cutoff is a config value set from the
chargeback delay distribution (*value open*). Trade-off: a later cutoff gives more complete
labels but staler training data; rules and score monitoring cover new fraud patterns in the gap.

## 6. Features

- Main feature groups and where each comes from.
- What must be computed the same way in training and serving.

## 7. Model

- Baseline (the simplest thing that could work).
- Main model and why.

## 8. Serving

- Batch or real-time, and why.
- How the model gets from training to serving.

## 9. Monitoring

- What you watch (inputs, predictions, latency, errors).
- What triggers an alert or retraining.

## 10. Failure modes

- What breaks, how you notice, what the system does when it happens.

## 11. At 100x scale

- What would break first, and what you would change.

## Open questions

- 
