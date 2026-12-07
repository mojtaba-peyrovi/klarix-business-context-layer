# Glossary

The words the business uses, with what each one means in the Olist data. A term that means two things has one row per meaning, so an agent or a person can pick the right one by context. Column paths are `schema.table.column`, as in the [data dictionary](data-dictionary.md).

| Term | Context | Definition | Source | Ambiguity note |
|---|---|---|---|---|
| Lead (MQL) | Seller acquisition | A marketing qualified lead: a person who asked Olist to contact them about selling on the marketplace. | `acquisition.marketing_qualified_leads.mql_id` | There is no outcome column. A lead counts as won only if `closed_deals` has a row for its `mql_id`. |
| Origin | Seller acquisition | The marketing channel a lead came from, such as organic search or paid search. | `acquisition.marketing_qualified_leads.origin` | Null for 60 leads, and `unknown` is a separate value on 1,099 more. |
| Landing page | Seller acquisition | The page where a lead signed up. | `acquisition.marketing_qualified_leads.landing_page_id` | Only the ID exists. Nothing describes the page. |
| SDR | Seller acquisition | Sales development representative: the person who first handles a lead. | `acquisition.closed_deals.sdr_id` | Only SDRs with a won deal appear. No table describes them. |
| Sales rep | Seller acquisition | The person who closes the deal. | `acquisition.closed_deals.sr_id` | Same limit as SDR. Only reps with a won deal appear. |
| Deal | Seller acquisition | A lead that was won and became a seller. | `acquisition.closed_deals.mql_id` | "Deal" always means a won deal. Lost deals are not stored (P3). |
| Business segment | Seller acquisition | The segment the new seller operates in, as an English label such as health_beauty. | `acquisition.closed_deals.business_segment` | Looks like a product category but only 11 of its 33 values match a catalog category. Do not join it to products. |
| Seller | Seller management | A merchant who lists products and sells them on the marketplace. | `sellers.sellers.seller_id` | 380 of 842 deal seller IDs are in this table. The other 462 have no record (P4). |
| Declared revenue | Seller management | The monthly revenue a seller told sales it had. | `acquisition.closed_deals.declared_monthly_revenue` | Self-reported. 797 of 842 deals declare 0, which most likely means "not declared". |
| Product | Catalog | A thing offered for sale. | `catalog.products.product_id` | Several sellers can sell one product: 1,225 products appear under more than one seller. |
| Category | Catalog | The product's category. | `catalog.products.product_category_name` | In Portuguese. 1.89% of products have no English name (P15). |
| Buyer | Ordering and payments | The person who places orders, identified across orders. | `ordering.customers.customer_unique_id` | 96,096 buyers across 99,441 orders (P11). |
| Customer (record) | Ordering and payments | The record an order points to. A new one is created for every order. | `ordering.customers.customer_id` | Resolves to a buyer through `customer_unique_id`. Do not use it to count people (P11). |
| Customer (seller) | Seller acquisition | In sales conversation, the company that buys Olist's service: the seller. | `acquisition.closed_deals.seller_id` | Resolves to Seller. Sales says "customer" for the seller, and the order side says it for the buyer. |
| Order | Ordering and payments | One purchase by one buyer. | `ordering.orders.order_id` | The grain of delivery and reviews. Not the grain of sellers: 1.3% of orders have several (P10). |
| Order status | Ordering and payments | The latest state of an order: created, approved, invoiced, processing, shipped, delivered, canceled or unavailable. | `ordering.orders.order_status` | One value per order. There is no history of earlier states. |
| Order item | Ordering and payments | One line of an order: a product from one seller at one price. | `ordering.order_items.order_item_id` | A sequence number within the order, not a product ID. The key is `order_id` with `order_item_id`. |
| Payment | Ordering and payments | One payment row for an order, in one payment type. | `ordering.order_payments.payment_sequential` | An order can have several rows. 2.98% do (P12). |
| Installment | Ordering and payments | One of the equal parts a payment is split into, chosen by the buyer. | `ordering.order_payments.payment_installments` | The count is for the payment row, not the order. The value 0 occurs in the data. |
| Voucher | Ordering and payments | A payment type that can cover part of an order next to another type. | `ordering.order_payments.payment_type` (value `voucher`) | A value of `payment_type`. The data holds no discount or price field for it. |
| Freight | Ordering and payments | The shipping charge for an item, in BRL. | `ordering.order_items.freight_value` | Orders with several items split the freight across the items. |
| Shipping limit date | Fulfilment | The deadline for the seller to hand an item to the carrier. | `ordering.order_items.shipping_limit_date` | Set per item. The dates run to 2020, beyond the order period, so check outliers before use (P1). |
| Estimated delivery date | Fulfilment | The delivery date promised to the buyer at purchase. | `ordering.orders.order_estimated_delivery_date` | A date with no time. The checks compare it to the delivered date by day. |
| Late | Fulfilment | Delivered on a later day than the estimated delivery date. | `ordering.orders.order_delivered_customer_date` | Not stored. The checks calculate it (P8). |
| Review | Customer feedback | A buyer's answer to the survey for one order: a score from 1 to 5 and an optional comment. | `feedback.order_reviews.review_id` | About the order, not the seller. 768 orders have none and 547 have several (P13). `review_id` is not unique on its own. |

Customer is the one ambiguous term. It resolves to Seller on the acquisition side and to Buyer on the order side.
