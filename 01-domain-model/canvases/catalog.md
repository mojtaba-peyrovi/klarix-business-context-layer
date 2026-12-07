# Catalog

Bounded context canvas for the Olist marketplace. The subdomain type and the relationships come from the [context map](../context-map.md). Check IDs (P1 to P15) point to the [profiling report](../profiling/report.md).

## Name

Catalog

## Purpose

Describe what can be bought: each product, its category, its photos and its size and weight. Ordering joins to a product on `product_id`. A product row has no price, no seller and no date.

## Strategic classification

| Aspect | Value | Reason |
|---|---|---|
| Domain | Supporting | It supplies product and category data to ordering. |
| Business model | Engagement creator | Buyers browse it before they order. |
| Evolution | Product | A product table with a category lookup. |

Business model and evolution are judgements. The data cannot show them.

## Domain roles

Specification model. Ordering refers to a product and never changes it.

## Inbound communication

| Collaborator | Message | Pattern | Evidence |
|---|---|---|---|
| Partner marketplaces (outside system) | Product listed, as the board draws it. | Not classified. No partner data exists in the dataset. | None. |

The board draws a flow from Seller onboarded to Product listed. The data does not support it: a product row carries no `seller_id`, so the seller of a product is visible only through `order_items`.

## Outbound communication

| Collaborator | Message | Pattern | Evidence |
|---|---|---|---|
| Ordering and payments | The product an item refers to: `order_items.product_id`. | Upstream/downstream. Catalog is upstream. | No item points to a missing product, across 112,650 items. |

## Ubiquitous language

| Term | Meaning in this context |
|---|---|
| Product | A thing offered for sale, identified by `product_id`. Several sellers can sell the same product. |
| Category | The product's category, stored in Portuguese. |
| Category translation | The lookup from a Portuguese category to its English name. It has 71 rows. |
| Listing | The act of putting a product on sale. The data has no timestamp for it. |
| `product_name_lenght` | The number of characters in the product name. The source misspells the column and the dataset keeps the typo. |

## Business decisions

- Each product has one category, or none.
- A product is listed once, and the data does not record when.

## Assumptions

- The category translation is complete enough to report on. It is not: 1.89% of products have no English name.
- Products are shared. 1,225 `product_id` values appear under more than one seller in `order_items`.
- Product dimensions are in centimetres and grams, as the dictionary states.

## Verification metrics

| Check | What it tests | Result |
|---|---|---|
| P1 | Row counts and date columns | 32,951 products and 71 translations. Neither catalog table has a date column. |
| P15 | Do products have an English category? | 623 of 32,951 (1.89%): 610 have no category and 13 have one with no translation. The untranslated names are `portateis_cozinha_e_preparadores_de_alimentos` and `pc_gamer`. |

## Open questions

- When was a product listed? Without a date, product age and catalog growth cannot be measured (P1).
- Which seller listed a product? The table has no seller key.
- Should the 610 products without a category be treated as unknown or as a category of their own (P15)?

---

Template: [Bounded Context Canvas v5](https://github.com/ddd-crew/bounded-context-canvas) by ddd-crew.
