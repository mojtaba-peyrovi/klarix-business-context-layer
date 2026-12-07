# Fulfilment

Bounded context canvas for the Olist marketplace. The subdomain type and the relationships come from the [context map](../context-map.md). Check IDs (P1 to P15) point to the [profiling report](../profiling/report.md).

## Name

Fulfilment

## Purpose

Get an approved order from the seller to the buyer by the promised date. The seller hands the order to a carrier before the shipping limit, and the carrier delivers before the estimated delivery date. Fulfilment has no table of its own. Its facts are timestamps on `ordering.orders` and the `shipping_limit_date` on each item.

## Strategic classification

| Aspect | Value | Reason |
|---|---|---|
| Domain | Core | Meeting the seller deadline and the delivery estimate shapes the buyer's experience. Late orders average a 2.27 review score against 4.29 on time (P14). |
| Business model | Engagement creator | On-time delivery goes with higher review scores. |
| Evolution | Custom built | The shipping limit and the delivery estimate are marketplace rules. |

Business model and evolution are judgements. The data cannot show them.

## Domain roles

Execution model, with a gateway to the logistics partners. The shipping limit is a deadline and not an enforced rule: 9.2% of items miss it.

## Inbound communication

| Collaborator | Message | Pattern | Evidence |
|---|---|---|---|
| Ordering and payments | Approved orders, their timestamps and each item's `shipping_limit_date`. | Customer/supplier. Fulfilment is the customer. | Fulfilment has no table. 9.2% of items reach the carrier after the shipping limit (P9). |
| Logistics partners (outside system) | The carrier and delivery dates: `order_delivered_carrier_date` and `order_delivered_customer_date`. | Anticorruption layer. Fulfilment translates the partners' data before using it. | 1,359 orders show the carrier date before approval, and 23 show delivery before the carrier date (P7). |

## Outbound communication

| Collaborator | Message | Pattern | Evidence |
|---|---|---|---|
| Logistics partners (outside system) | Order handed to carrier, as the board draws it. | Anticorruption layer. | The dataset holds only the dates that come back. |

The board draws an arrow from Order delivered to the survey policy in Customer feedback. The context map has no edge from Fulfilment to feedback, because the review links to the order. See the open questions.

## Ubiquitous language

| Term | Meaning in this context |
|---|---|
| Shipping limit date | The deadline for the seller to hand an item to the carrier. Set per item. |
| Handed to carrier | The moment the carrier takes the order: `order_delivered_carrier_date`. |
| Delivered | The moment the buyer receives the order: `order_delivered_customer_date`. |
| Estimated delivery date | The date promised to the buyer at purchase. |
| Late | Delivered on a later day than the estimated delivery date. The checks compare days and ignore the time of day. |
| Seller missed the limit | Any item reached the carrier after its shipping limit date. |

## Business decisions

- When payment is approved, the seller must ship by the limit date (board policy).
- An order is late when its delivered day is after its estimated day.
- No rule in the data says what happens when a seller misses the limit.

## Assumptions

- Carrier and delivery dates come from the logistics partners and may contain errors. The anomalies in P7 suggest they do.
- The limit applies to each item and the carrier date applies to the whole order, so an order counts as missed when the carrier date falls after the limit of any of its items (P9).
- All timestamps share one time zone. The source does not say.

## Verification metrics

| Check | What it tests | Result |
|---|---|---|
| P6 | Are carrier and delivery dates filled to match the status? | Delivered orders fill both in nearly every case. Shipped orders have no delivery date, as expected. |
| P7 | Do the timestamps run in order? | 1,359 orders show the carrier date before approval, and 23 show delivery before the carrier date. 14 delivered orders have no approval date. |
| P8 | How many deliveries are late? | 6,535 of 96,476 (6.77%). The median is 7 days late and the worst is 188. |
| P9 | Do sellers meet the shipping limit, and does it matter? | 10,249 of 111,456 items (9.2%) reached the carrier after the limit. Orders where the seller missed the limit arrive late 20.79% of the time, against 5.38% for the rest. |

## Open questions

- When an order is late, is the seller or the carrier at fault? P9 shows that late deliveries are likelier after a missed limit. It does not show who caused any single delay.
- Which carrier handled an order? The dataset does not say, so partners cannot be compared.
- Does the survey start from Fulfilment (Order delivered) or from Ordering? The board and the map draw it differently.
- Are the 1,359 carrier-before-approval dates data errors, or sellers shipping before payment cleared (P7)?

---

Template: [Bounded Context Canvas v5](https://github.com/ddd-crew/bounded-context-canvas) by ddd-crew.
