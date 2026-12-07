# Part 1: Domain model

A documented domain model of the Olist marketplace that a person and an agent can both read. It covers sellers, orders, payments, fulfilment and reviews, built from two public Olist datasets.

## Data model

Olist ships no foreign keys. This diagram shows the joins the data supports, each one measured for orphans in [erd.md](erd.md).

<!-- erd:start -->

```mermaid
erDiagram
  acquisition_marketing_qualified_leads {
    string mql_id PK
    date first_contact_date
    string landing_page_id
    string origin
  }
  acquisition_closed_deals {
    string mql_id PK,FK
    string seller_id FK
    string sdr_id
    string sr_id
    timestamp won_date
    string business_segment
    string lead_type
    string lead_behaviour_profile
    bool has_company
    bool has_gtin
    string average_stock
    string business_type
    float declared_product_catalog_size
    float declared_monthly_revenue
  }
  sellers_sellers {
    string seller_id PK
    string seller_zip_code_prefix FK
    string seller_city
    string seller_state
  }
  catalog_products {
    string product_id PK
    string product_category_name FK
    int product_name_lenght
    int product_description_lenght
    int product_photos_qty
    int product_weight_g
    int product_length_cm
    int product_height_cm
    int product_width_cm
  }
  catalog_product_category_name_translation {
    string product_category_name PK
    string product_category_name_english
  }
  ordering_orders {
    string order_id PK
    string customer_id FK
    string order_status
    timestamp order_purchase_timestamp
    timestamp order_approved_at
    timestamp order_delivered_carrier_date
    timestamp order_delivered_customer_date
    timestamp order_estimated_delivery_date
  }
  ordering_order_items {
    string order_id PK,FK
    int order_item_id PK
    string product_id FK
    string seller_id FK
    timestamp shipping_limit_date
    float price
    float freight_value
  }
  ordering_order_payments {
    string order_id PK,FK
    int payment_sequential PK
    string payment_type
    int payment_installments
    float payment_value
  }
  ordering_customers {
    string customer_id PK
    string customer_unique_id
    string customer_zip_code_prefix FK
    string customer_city
    string customer_state
  }
  feedback_order_reviews {
    string review_id PK
    string order_id PK,FK
    int review_score
    string review_comment_title
    string review_comment_message
    timestamp review_creation_date
    timestamp review_answer_timestamp
  }
  reference_geolocation {
    string geolocation_zip_code_prefix
    float geolocation_lat
    float geolocation_lng
    string geolocation_city
    string geolocation_state
  }
  acquisition_marketing_qualified_leads ||--o| acquisition_closed_deals : "mql_id"
  sellers_sellers |o--o| acquisition_closed_deals : "seller_id"
  sellers_sellers ||--o{ ordering_order_items : "seller_id"
  catalog_products ||--o{ ordering_order_items : "product_id"
  ordering_orders ||--o{ ordering_order_items : "order_id"
  ordering_orders ||--o{ ordering_order_payments : "order_id"
  ordering_customers ||--o| ordering_orders : "customer_id"
  ordering_orders ||--o{ feedback_order_reviews : "order_id"
  catalog_product_category_name_translation |o--o{ catalog_products : "category name"
  reference_geolocation }o..o{ ordering_customers : "zip prefix (soft)"
  reference_geolocation }o..o{ sellers_sellers : "zip prefix (soft)"
```

<!-- erd:end -->

## Event model

The board is a Big Picture EventStorming of the whole marketplace, from a seller lead to a customer review. A hotspot that a profiling check tests carries that check's ID (P1 to P15), which links it to the evidence in [report.md](profiling/report.md). The image below is scaled to fit the page; click it to open the full-size SVG.

<a href="eventstorming/board.svg">
  <img src="eventstorming/board.svg" alt="Big Picture EventStorming board of the Olist marketplace, six lanes from seller acquisition to customer feedback" width="100%">
</a>

[build_board.py](eventstorming/build_board.py) generates the SVG and an editable [board.excalidraw](eventstorming/board.excalidraw) from [board.yaml](eventstorming/board.yaml). Edit the YAML and re-run the script rather than editing the outputs.

## Context map

How the six bounded contexts depend on each other. Subdomain types, the evidence behind each relationship and the notes are in [context-map.md](context-map.md).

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

## Artifacts

| Artifact | Status |
|---|---|
| [Data dictionary](data-dictionary.md) | Done |
| [Profiling report](profiling/report.md), checks P1 to P15 | Done |
| [ERD with join integrity](erd.md) | Done |
| [EventStorming board](eventstorming/board.svg), source in [board.yaml](eventstorming/board.yaml) | Done |
| [Context map](context-map.md) | Done |
| Bounded context canvases: [Seller acquisition](canvases/seller-acquisition.md), [Seller management](canvases/seller-management.md), [Catalog](canvases/catalog.md), [Ordering and payments](canvases/ordering-and-payments.md), [Fulfilment](canvases/fulfilment.md), [Customer feedback](canvases/customer-feedback.md) | Done |
| [Glossary](glossary.md) | Done |
| [Hotspot register](hotspots.md) | Done |
| [business-map.yaml](business-map.yaml) and [schema](business-map.schema.json), checked by [tests](tests/test_business_map.py) | Done |

## Reading list

- Vlad Khononov, [*Learning Domain-Driven Design*](https://www.oreilly.com/library/view/learning-domain-driven-design/9781098100124/)
- Eric Evans, [*Domain-Driven Design Reference*](https://www.domainlanguage.com/ddd/reference/)
- ddd-crew: [bounded-context-canvas](https://github.com/ddd-crew/bounded-context-canvas), [context-mapping](https://github.com/ddd-crew/context-mapping), [eventstorming-glossary-cheat-sheet](https://github.com/ddd-crew/eventstorming-glossary-cheat-sheet), [ddd-starter-modelling-process](https://github.com/ddd-crew/ddd-starter-modelling-process)
- [mariuszgil/awesome-eventstorming](https://github.com/mariuszgil/awesome-eventstorming)
