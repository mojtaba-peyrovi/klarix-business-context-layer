# Ordering and payments

Bounded context canvas for the Olist marketplace. The subdomain type and the relationships come from the [context map](../context-map.md). Check IDs (P1 to P15) point to the [profiling report](../profiling/report.md).

## Name

Ordering and payments

## Purpose

Record what a buyer bought, from which sellers, and how it was paid. An order holds one or more items. Each item names a product and a seller, and an order can be paid with several payment rows. The context also holds the order's delivery timestamps, because the dataset has no table for fulfilment.

## Strategic classification

| Aspect | Value | Reason |
|---|---|---|
| Domain | Supporting | It records what was bought and how it was paid. Payment processing sits with an outside gateway. |
| Business model | Revenue generator | Every sale passes through it. |
| Evolution | Custom built | Orders carry marketplace rules, such as several sellers per order. |

Business model and evolution are judgements. The data cannot show them.

## Domain roles

Execution model. It records orders as they move through statuses. For payments it adopts the gateway's vocabulary and does not translate it.

## Inbound communication

| Collaborator | Message | Pattern | Evidence |
|---|---|---|---|
| Seller management | The seller of each item: `order_items.seller_id`. | Upstream/downstream. Ordering is downstream. | No item points to a missing seller, across 112,650 items. |
| Catalog | The product of each item: `order_items.product_id`. | Upstream/downstream. Ordering is downstream. | No item points to a missing product, across 112,650 items. |
| Payment gateway (outside system) | Payment approved, with `payment_type`, `payment_sequential` and `payment_installments`. | Conformist. Ordering takes the gateway's model as it is. | 2.98% of orders have several payment rows (P12). |

## Outbound communication

| Collaborator | Message | Pattern | Evidence |
|---|---|---|---|
| Fulfilment | Approved orders with their timestamps and each item's `shipping_limit_date`. | Customer/supplier. Ordering supplies, fulfilment is the customer. | 9.2% of items reach the carrier after the shipping limit (P9). |
| Customer feedback | The order a review is about: `order_reviews.order_id`. | Upstream/downstream. Ordering is upstream. | 768 orders have no review and 547 have several (P13). |

## Ubiquitous language

| Term | Meaning in this context |
|---|---|
| Order | A purchase by one buyer, placed at `order_purchase_timestamp`. |
| Order item | One line of an order. `order_item_id` is a sequence number within the order and does not identify a product. |
| Buyer | A person, identified by `customer_unique_id`. |
| Customer | Here, the record `customer_id`, which is issued fresh for every order. Use the buyer to count people. |
| Order status | One of created, approved, invoiced, processing, shipped, delivered, canceled or unavailable. |
| Payment | One payment row for an order, in one payment type. |
| Installment | One of the equal parts a card payment is split into. Chosen by the buyer. |
| Voucher | A payment type that can cover part of an order next to another type. 2,246 orders mix payment types (P12). |
| Freight | The shipping charge for an item. Orders with several items split it across items. |

## Business decisions

- An order is approved when payment is approved. The board policy that sends the order to the seller starts there.
- An order can hold items from several sellers, and a buyer can pay with several methods.
- An order can be canceled or marked unavailable. Neither status has a timestamp.

## Assumptions

- `order_status` is the latest state of an order and not a history of states.
- A buyer is `customer_unique_id`. `customer_id` is one-to-one with orders: 99,441 values for 99,441 orders.
- Payments add up to the item total. This holds for all but 380 of 98,665 compared orders (0.39%).
- `order_id` links items, payments and reviews to the same order. No row points to a missing order.

## Verification metrics

| Check | What it tests | Result |
|---|---|---|
| P5 | Distribution of order status | 97.02% delivered. Canceled and unavailable orders make up 1.24%. |
| P6 | Are timestamps filled to match the status? | Delivered orders fill the carrier date in 100% of cases. Canceled orders fill it in 12%. |
| P10 | How many orders have more than one seller? | 1,278 of 98,666 orders with items (1.3%), up to 5 sellers. 775 orders have no items. |
| P11 | Is `customer_id` a person? | No: 99,441 `customer_id` values map to 96,096 buyers (3.36% inflation). 2,997 buyers ordered more than once. |
| P12 | How many payment rows per order? | 2,961 orders (2.98%) have more than one, up to 29. Credit card covers 78.34% of value. |

## Open questions

- Which seller counts as "the seller" of an order that has several (P10)?
- Which timestamp marks an order as invoiced or canceled? The orders table holds neither.
- Should reporting count buyers or orders when it says "customers" (P11)?
- Why do 380 orders have a payment total that differs from the item total (P12)?

---

Template: [Bounded Context Canvas v5](https://github.com/ddd-crew/bounded-context-canvas) by ddd-crew.
