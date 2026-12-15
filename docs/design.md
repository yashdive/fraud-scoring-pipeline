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

*Data freshness (open). Out of scope (open).*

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
