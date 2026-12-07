# Seller management

Bounded context canvas for the Olist marketplace. The subdomain type and the relationships come from the [context map](../context-map.md). Check IDs (P1 to P15) point to the [profiling report](../profiling/report.md).

## Name

Seller management

## Purpose

Keep one record per seller: who the seller is and where they are. Ordering joins to this record on `seller_id`. The record holds a city, a state and a zip prefix, and no status or dates.

## Strategic classification

| Aspect | Value | Reason |
|---|---|---|
| Domain | Supporting | It supplies the seller record and adds no differentiation. |
| Business model | Cost reduction | The seller record is held once and every other context reads it. |
| Evolution | Product | A plain record with no behaviour of its own in the data. |

Business model and evolution are judgements. The data cannot show them.

## Domain roles

Specification model. Other contexts refer to the seller record and do not change it. The data shows no approval step before a seller can sell.

## Inbound communication

| Collaborator | Message | Pattern | Evidence |
|---|---|---|---|
| Seller acquisition | Deal won, carried by `closed_deals.seller_id`. The board policy "When deal won, create seller" reacts to it. | Customer/supplier. Management is the customer. | 462 of 842 deal seller IDs have no seller record (P4). |

## Outbound communication

| Collaborator | Message | Pattern | Evidence |
|---|---|---|---|
| Ordering and payments | The seller ID that each item carries: `order_items.seller_id`. | Upstream/downstream. Management is upstream. | All 3,095 sellers with items exist in the seller table (P4). |

The board has no arrow for this edge. The ERD supports it, so the context map carries it.

## Ubiquitous language

| Term | Meaning in this context |
|---|---|
| Seller | A merchant who lists products and sells them through the marketplace. |
| Seller ID | The stable key of a seller. Created from a won deal, or present without one. |
| Zip code prefix | The first 5 digits of the seller's zip code. The join to geolocation is soft. |
| Onboarding | The step from won deal to active seller. The data has no timestamp for it. |
| Declared revenue | A figure the seller reported to sales. It lives on the deal row, not the seller row. |

## Business decisions

- A won deal creates a seller record (board policy).
- Whether a seller is active or blocked is not recorded. Sellers exist or they do not.

## Assumptions

- `seller_id` is the only key that matters to other contexts. Ordering holds no seller attribute of its own.
- A seller without a deal row came in some other way. The data does not say how.
- `seller_city` is free text. 17 of the 3,095 values contain digits or symbols, so do not group by city without cleaning it.

## Verification metrics

| Check | What it tests | Result |
|---|---|---|
| P1 | Row count of the seller table | 3,095 sellers. |
| P4 | Do deal sellers appear in the seller table, and do item sellers? | 380 of 842 deal sellers are present (45.1%). 2,715 of 3,095 sellers have no deal row. No item seller is missing from the table. |

Two hotspots sit on this context. "No onboarding timestamp" is tied to P4, which can test the link between deal and seller only by ID. "Declared revenue is self-reported" has no check.

## Open questions

- When does a seller become active? The data has no onboarding date (P4).
- How did the 2,715 sellers without a deal row join? Before the lead period (P2), or by another route?
- Can a seller leave or be suspended? The seller table has no status.

---

Template: [Bounded Context Canvas v5](https://github.com/ddd-crew/bounded-context-canvas) by ddd-crew.
