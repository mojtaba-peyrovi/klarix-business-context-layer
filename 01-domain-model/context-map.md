# Context map

How the six bounded contexts on the [EventStorming board](eventstorming/board.svg) depend on each other. Each edge names a DDD relationship pattern and the column that carries the link.

```mermaid
flowchart LR
  ACQ["Seller acquisition"]:::core
  MGT["Seller management"]:::supporting
  CAT["Catalog"]:::supporting
  ORD["Ordering and payments"]:::supporting
  FUL["Fulfilment"]:::core
  FBK["Customer feedback"]:::generic
  PAY(["Payment gateway"]):::external
  LOG(["Logistics partners"]):::external

  ACQ -->|"customer/supplier<br/>seller_id hand-off"| MGT
  MGT -->|"upstream/downstream<br/>seller_id"| ORD
  CAT -->|"upstream/downstream<br/>product_id"| ORD
  ORD -->|"conformist"| PAY
  ORD -->|"customer/supplier<br/>order dates"| FUL
  FUL -->|"anticorruption layer"| LOG
  ORD -->|"upstream/downstream<br/>order_id"| FBK

  classDef core fill:#A5D8FF,stroke:#1971C2,color:#1E1E1E
  classDef supporting fill:#F1F3F5,stroke:#868E96,color:#1E1E1E
  classDef generic fill:#FFF3BF,stroke:#F08C00,color:#1E1E1E
  classDef external fill:#FFFFFF,stroke:#495057,stroke-dasharray:4 3,color:#1E1E1E
```

Blue boxes are core: the work that sets the business apart. Grey boxes are supporting, and yellow boxes are generic, meaning a solved problem. Dashed boxes are outside systems. An arrow points from the context that provides something to the context that depends on it. The two arrows to outside systems are the exception: they point out to the partner, whose model we have to deal with.

## Subdomain types

| Context | Type | Reason |
|---|---|---|
| Seller acquisition | Core | The funnel decides which sellers join the marketplace, and only 842 of 8,000 leads became deals (P3). |
| Seller management | Supporting | Keeps the seller record that ordering joins on and adds no differentiation. 462 of 842 deal seller_ids have no record here (P4). |
| Catalog | Supporting | Supplies product and category data to ordering. 1.89% of products have no English category (P15). |
| Ordering and payments | Supporting | Records what was bought and how it was paid. Payment processing is delegated to an external gateway. |
| Fulfilment | Core | Meeting the seller deadline and the delivery estimate shapes the customer's experience. Late orders average a 2.27 review score against 4.29 on time (P14). |
| Customer feedback | Generic | Collecting a score and a comment after delivery is a solved problem. The open question is who acts on a low score. |

The types are a modelling judgement made from the data. The data does not prove them, and a real engagement would confirm them with the business.

## Relationships

| From | To | Pattern | What crosses | Evidence |
|---|---|---|---|---|
| Seller acquisition | Seller management | Customer/supplier | `closed_deals.seller_id` to `sellers.seller_id` | 462 of 842 deal seller_ids have no seller record (P4). |
| Seller management | Ordering and payments | Upstream/downstream | `order_items.seller_id` | No orphans in 112,650 items. |
| Catalog | Ordering and payments | Upstream/downstream | `order_items.product_id` | No orphans in 112,650 items. |
| Ordering and payments | Payment gateway | Conformist | `payment_type`, `payment_sequential`, `payment_installments` | Ordering adopts the gateway's payment vocabulary. 2.98% of orders have several payment rows (P12). |
| Ordering and payments | Fulfilment | Customer/supplier | Order timestamps and `shipping_limit_date` | Fulfilment has no table of its own. 9.2% of items reach the carrier after the seller deadline (P9). |
| Fulfilment | Logistics partners | Anticorruption layer | `order_delivered_carrier_date`, `order_delivered_customer_date` | 1,359 orders show the carrier date before approval, and 23 show delivery before the carrier date (P7). |
| Ordering and payments | Customer feedback | Upstream/downstream | `order_reviews.order_id` | 768 orders have no review and 547 have several (P13). |

## Notes

- The board has no arrow from Seller management to Ordering. The ERD joins `order_items.seller_id` to `sellers` with no orphans, so the map carries the edge.
- `reference.geolocation` is shared lookup data, not a context. It joins to customers and sellers by zip prefix only, and the join is soft (see [erd.md](erd.md)).
- Landing pages and Partner marketplaces appear on the board as external systems. They have no data here, so the map leaves them out.

## Reading

- Eric Evans, *Domain-Driven Design Reference*, on context maps
- ddd-crew, [context-mapping](https://github.com/ddd-crew/context-mapping)
