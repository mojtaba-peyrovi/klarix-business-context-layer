# Seller acquisition

Bounded context canvas for the Olist marketplace. The subdomain type and the relationships come from the [context map](../context-map.md). Check IDs (P1 to P15) point to the [profiling report](../profiling/report.md).

## Name

Seller acquisition

## Purpose

Turn people who ask to sell on the marketplace into sellers. A lead signs up on a landing page, a sales development representative (SDR) contacts it, and a sales rep wins or loses it. Only won deals leave a row in the data.

## Strategic classification

| Aspect | Value | Reason |
|---|---|---|
| Domain | Core | The funnel decides which sellers join. Only 842 of 8,000 leads became deals (P3). |
| Business model | Revenue generator | More sellers put more items on sale. |
| Evolution | Custom built | The funnel has its own roles, lead types and behaviour profiles. |

Business model and evolution are judgements. The data cannot show them.

## Domain roles

Execution model. It records work done by SDRs and sales reps. The data holds no qualification rule, so the context cannot say why a lead was lost.

## Inbound communication

| Collaborator | Message | Pattern | Evidence |
|---|---|---|---|
| Landing pages (outside system) | Lead captured: a visitor asks to be contacted. Arrives as a `marketing_qualified_leads` row with `landing_page_id` and `origin`. | Not classified. The dataset holds only the landing page ID. | 8,000 leads from 495 landing pages. |

## Outbound communication

| Collaborator | Message | Pattern | Evidence |
|---|---|---|---|
| Seller management | Deal won, carried by `closed_deals.seller_id`. | Customer/supplier. Acquisition supplies the seller ID and management is the customer. | 462 of 842 deal seller IDs have no seller record (P4). |

Leads link to sellers only through `closed_deals.mql_id`. Every one of the 842 deals has a matching lead (P3).

## Ubiquitous language

| Term | Meaning in this context |
|---|---|
| Lead (MQL) | A marketing qualified lead: someone who asked Olist to contact them about selling. |
| SDR | The sales development representative who first handles the lead. |
| Sales rep | The person who closes the deal. |
| Deal | A won lead. A lost lead has no deal row. |
| Origin | The marketing channel the lead came from. Null for 60 leads. |
| Business segment | The segment the new seller operates in, such as health_beauty. Do not join it to product categories. |
| Customer | Ambiguous. In sales conversation it means the seller, the company that buys Olist's service. On the order side it means the buyer. |

## Business decisions

- An SDR contacts a lead and hands it to a sales rep.
- The rep wins or loses the deal. The data records the win and its date, and nothing about a loss.
- A won deal triggers the creation of a seller record, which Seller management owns.

## Assumptions

- `mql_id` identifies the same lead in both tables. No deal is without a lead (P3).
- Lead to seller is a one-way link, from `closed_deals`. No lead carries a seller ID.
- The declared fields (`declared_monthly_revenue`, `declared_product_catalog_size`, `average_stock`) are self-reported. 797 of 842 deals declare a revenue of 0, which most likely means "not declared".
- `won_date` is a timestamp and `first_contact_date` is a date, so the checks compare them at day level.

## Verification metrics

| Check | What it tests | Result |
|---|---|---|
| P2 | Do the lead period and the order period overlap? | They overlap for 351 days, and all 8,000 leads fall inside. |
| P3 | How many leads become deals, and does every deal have a lead? | 842 of 8,000 (10.5%). By origin it runs from 2.7% for `other` to 16.3% for `unknown`, and 23.3% on the 60 leads with no origin. No deal lacks a lead. Median 14 days from first contact to win, and one deal was won before first contact. |
| P4 | Do deal sellers exist in the seller table? | 380 of 842 (45.1%). All 380 have order items. |

Two hotspots on this context have no check: customer means seller, and declared revenue is self-reported.

## Open questions

- What happened to the 7,158 leads that did not become deals? There is no lost date and no lost reason (P3).
- Why do 462 deal seller IDs have no record in the seller table (P4)?
- Does a declared revenue of 0 mean "not declared" or "no revenue"?
- Which meaning of "customer" does the business use when it says it out loud?

---

Template: [Bounded Context Canvas v5](https://github.com/ddd-crew/bounded-context-canvas) by ddd-crew.
