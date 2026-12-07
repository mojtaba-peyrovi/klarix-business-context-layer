# Customer feedback

Bounded context canvas for the Olist marketplace. The subdomain type and the relationships come from the [context map](../context-map.md). Check IDs (P1 to P15) point to the [profiling report](../profiling/report.md).

## Name

Customer feedback

## Purpose

Ask the buyer how the order went and keep the answer. A survey goes out after delivery, and the buyer replies with a score from 1 to 5 and an optional comment. The review is about the order. It names no seller and no product.

## Strategic classification

| Aspect | Value | Reason |
|---|---|---|
| Domain | Generic | Sending a survey and storing a score is a solved problem. |
| Business model | Engagement creator | It collects the buyer's view of the marketplace. |
| Evolution | Commodity | Survey tools are widely available. |

Business model and evolution are judgements. The data cannot show them.

## Domain roles

Analysis model. It collects scores that people read afterwards. The data shows nothing that acts on a score.

## Inbound communication

| Collaborator | Message | Pattern | Evidence |
|---|---|---|---|
| Ordering and payments | The order to review: `order_reviews.order_id`. | Upstream/downstream. Feedback is downstream. | 768 orders have no review and 547 have several (P13). No review points to a missing order. |

## Outbound communication

None found. The board shows no event after Review submitted, and no table in the dataset records a reaction to a score.

## Ubiquitous language

| Term | Meaning in this context |
|---|---|
| Review | A buyer's answer to the survey for one order: a score, and sometimes a comment. |
| Review score | A whole number from 1 (worst) to 5 (best). |
| Survey | The request sent after delivery. `review_creation_date` is the day it went out. |
| Answer timestamp | When the buyer replied: `review_answer_timestamp`. |
| Comment | Optional text in Portuguese, with an optional title. |

## Business decisions

- When an order is delivered, a survey is sent (board policy).
- A buyer can answer more than once, and the data keeps every answer.
- Who acts on a low score is not recorded.

## Assumptions

- A review describes the whole order. It is not a rating of a seller, a product or a carrier.
- `review_id` is not unique on its own. The key is `review_id` with `order_id`.
- Comments are in Portuguese, so any text analysis needs a Portuguese model.

## Verification metrics

| Check | What it tests | Result |
|---|---|---|
| P13 | How many reviews does an order have? | 768 orders have none, 98,126 have one, and 547 have two or more. `review_id` repeats on 814 rows. 57.78% of reviews score 5 and 11.51% score 1. |
| P14 | Does the score move with delivery timing? | On-time orders average 4.29 and late orders average 2.27. By days late: 3.29 for 1 to 3 days, 2.10 for 4 to 7 days and 1.70 for 8 or more. |

P14 compares days, so an order delivered on the estimated day counts as on time.

## Open questions

- Who acts on a low score, and how? Nothing in the data shows a follow-up.
- Which review counts for the 547 orders that have several (P13)?
- Should a review of a multi-seller order count against every seller on it (P10, P13)?
- Does the survey start from Fulfilment or from Ordering? The board draws it from delivery and the map draws it from the order.

---

Template: [Bounded Context Canvas v5](https://github.com/ddd-crew/bounded-context-canvas) by ddd-crew.
