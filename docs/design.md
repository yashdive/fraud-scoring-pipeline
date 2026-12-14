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
  Thresholds are set in Metrics (section 3).
- **Response-time promise (SLA) to merchants:** 4 hours for instant-delivery products. Gift cards
  and similar are bought for near-term use (a flight, a sale ending soon); 4 hours keeps that
  possible, longer loses customers. Physical goods get a longer SLA (*value open*).
- Which `ProductCD` values count as instant delivery is an **assumption kept in config**: the
  data has no delivery-type column and Vesta never defined `ProductCD`.
- **Outside review hours**, held orders wait for the next review shift (like a bank's cutoff
  time). If still undecided at that shift's deadline: **cancel (fail-closed)**. Default chosen
  because delivered digital goods can't be recovered; to be checked against real costs in Metrics.

*Non-functional (open): how often the pipeline runs, orders per run, reviewer capacity per shift,
how fresh the data must be.*

*Out of scope (open).*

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
