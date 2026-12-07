# Hotspot register

One row for each red note on the [EventStorming board](eventstorming/board.svg). Evidence is a check ID from the [profiling report](profiling/report.md) with the number that matters, or "No check" where the data holds nothing to test. The IDs in the first column match [board.yaml](eventstorming/board.yaml).

Each hotspot has exactly one disposition:

- `rule`: the answer is known from the data and goes into [business-map.yaml](business-map.yaml) as a rule with the ID in the last column.
- `client_question`: the data cannot answer it, and a real engagement would put it to the client.
- `eval_question`: a model can get it wrong, so it becomes a test question in Part 5.

| ID | Hotspot | Context | Evidence | Disposition | Rule ID | Reason |
|---|---|---|---|---|---|---|
| hs_lost_deals | Lost deals invisible | Seller acquisition | P3: 7,158 of 8,000 leads never became deals, and no table records why. | client_question | - | Only the sales team knows why leads were lost. |
| hs_customer_means_seller | Customer means seller here | Seller acquisition | No check. Sales uses "customer" for the seller. | eval_question | - | A question such as "how many customers do we have?" has two valid readings, and a good answer says which one it picked. |
| hs_declared_revenue | Declared revenue is self-reported | Seller management | No check. 797 of 842 deals declare a revenue of 0 (data dictionary). | rule | declared_revenue_self_reported | The data settles it: the field is a seller's own claim and must not be summed as revenue. |
| hs_no_onboarding_ts | No onboarding timestamp | Seller management | P4: 462 of 842 deal seller IDs have no seller record, and no table dates the onboarding. | client_question | - | Time to onboard cannot be measured, so the client has to say where that date lives. |
| hs_no_listing_ts | No listing timestamp | Catalog | P1: neither catalog table has a date column. | client_question | - | Product age and catalog growth need a listing date that the data lacks. |
| hs_categories_pt | Categories in Portuguese | Catalog | P15: 623 of 32,951 products (1.89%) have no English category. | rule | category_english_with_fallback | Report the English name where it exists and fall back to the Portuguese name, and never drop the product. |
| hs_many_sellers | One order, many sellers | Ordering and payments | P10: 1,278 of 98,666 orders with items (1.3%) have several sellers, up to 5. | rule | order_has_many_sellers | Seller figures come from order items, because an order has no single seller. |
| hs_customer_id | customer_id is per order | Ordering and payments | P11: 99,441 `customer_id` values for 96,096 buyers. | rule | customer_id_is_per_order | Count people with `customer_unique_id`, and count orders with `order_id`. |
| hs_late_who | Late: seller or carrier? | Fulfilment | P9: 9.2% of items reach the carrier after the shipping limit. Orders where the seller missed the limit arrive late 20.79% of the time, against 5.38% for the rest. | eval_question | - | The numbers show an association and cannot assign blame. A good answer says so. |
| hs_review_per_order | Review is per order, not seller | Customer feedback | P13: 768 orders have no review and 547 have several. | rule | review_belongs_to_order | A score describes the order. Never credit it to one seller on a multi-seller order. |
| hs_low_score | Low score: who acts? | Customer feedback | P14: late orders average 2.27 against 4.29 on time. | client_question | - | Nothing in the data shows who follows up on a low score. |

Eleven hotspots: five `rule`, four `client_question` and two `eval_question`.
