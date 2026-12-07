-- Profiling checks P1 to P15. Each block starts with "-- @<check>.<part> <title>".
-- profile.py runs every block and writes report.md.
-- Date-level comparison is used where one side is a date without time (estimated delivery).

-- @P1.a Row counts per table
SELECT 'acquisition.marketing_qualified_leads' AS tbl, count(*) AS n_rows FROM acquisition.marketing_qualified_leads
UNION ALL SELECT 'acquisition.closed_deals', count(*) FROM acquisition.closed_deals
UNION ALL SELECT 'sellers.sellers', count(*) FROM sellers.sellers
UNION ALL SELECT 'catalog.products', count(*) FROM catalog.products
UNION ALL SELECT 'catalog.product_category_name_translation', count(*) FROM catalog.product_category_name_translation
UNION ALL SELECT 'ordering.orders', count(*) FROM ordering.orders
UNION ALL SELECT 'ordering.order_items', count(*) FROM ordering.order_items
UNION ALL SELECT 'ordering.order_payments', count(*) FROM ordering.order_payments
UNION ALL SELECT 'ordering.customers', count(*) FROM ordering.customers
UNION ALL SELECT 'feedback.order_reviews', count(*) FROM feedback.order_reviews
UNION ALL SELECT 'reference.geolocation', count(*) FROM reference.geolocation;

-- @P1.b Min and max per date column
SELECT 'acquisition.marketing_qualified_leads' AS tbl, 'first_contact_date' AS col, min(first_contact_date)::DATE AS min_date, max(first_contact_date)::DATE AS max_date, count(first_contact_date) AS n_filled FROM acquisition.marketing_qualified_leads
UNION ALL SELECT 'acquisition.closed_deals', 'won_date', min(won_date)::DATE, max(won_date)::DATE, count(won_date) FROM acquisition.closed_deals
UNION ALL SELECT 'ordering.orders', 'order_purchase_timestamp', min(order_purchase_timestamp)::DATE, max(order_purchase_timestamp)::DATE, count(order_purchase_timestamp) FROM ordering.orders
UNION ALL SELECT 'ordering.orders', 'order_approved_at', min(order_approved_at)::DATE, max(order_approved_at)::DATE, count(order_approved_at) FROM ordering.orders
UNION ALL SELECT 'ordering.orders', 'order_delivered_carrier_date', min(order_delivered_carrier_date)::DATE, max(order_delivered_carrier_date)::DATE, count(order_delivered_carrier_date) FROM ordering.orders
UNION ALL SELECT 'ordering.orders', 'order_delivered_customer_date', min(order_delivered_customer_date)::DATE, max(order_delivered_customer_date)::DATE, count(order_delivered_customer_date) FROM ordering.orders
UNION ALL SELECT 'ordering.orders', 'order_estimated_delivery_date', min(order_estimated_delivery_date)::DATE, max(order_estimated_delivery_date)::DATE, count(order_estimated_delivery_date) FROM ordering.orders
UNION ALL SELECT 'ordering.order_items', 'shipping_limit_date', min(shipping_limit_date)::DATE, max(shipping_limit_date)::DATE, count(shipping_limit_date) FROM ordering.order_items
UNION ALL SELECT 'feedback.order_reviews', 'review_creation_date', min(review_creation_date)::DATE, max(review_creation_date)::DATE, count(review_creation_date) FROM feedback.order_reviews
UNION ALL SELECT 'feedback.order_reviews', 'review_answer_timestamp', min(review_answer_timestamp)::DATE, max(review_answer_timestamp)::DATE, count(review_answer_timestamp) FROM feedback.order_reviews;

-- @P2.a Date range by series
SELECT 'mql first_contact_date' AS series, min(first_contact_date)::DATE AS min_date, max(first_contact_date)::DATE AS max_date FROM acquisition.marketing_qualified_leads
UNION ALL SELECT 'closed deal won_date', min(won_date)::DATE, max(won_date)::DATE FROM acquisition.closed_deals
UNION ALL SELECT 'order purchase', min(order_purchase_timestamp)::DATE, max(order_purchase_timestamp)::DATE FROM ordering.orders;

-- @P2.b Overlap of MQL period and order period
WITH m AS (SELECT min(first_contact_date)::DATE AS mn, max(first_contact_date)::DATE AS mx FROM acquisition.marketing_qualified_leads),
     o AS (SELECT min(order_purchase_timestamp)::DATE AS mn, max(order_purchase_timestamp)::DATE AS mx FROM ordering.orders),
     ov AS (SELECT greatest(m.mn, o.mn) AS s, least(m.mx, o.mx) AS e FROM m, o)
SELECT ov.s AS overlap_start, ov.e AS overlap_end, date_diff('day', ov.s, ov.e) AS overlap_days,
       (SELECT count(*) FROM ordering.orders WHERE order_purchase_timestamp::DATE BETWEEN ov.s AND ov.e) AS orders_in_overlap,
       (SELECT count(*) FROM ordering.orders) AS orders_total,
       (SELECT count(*) FROM acquisition.marketing_qualified_leads WHERE first_contact_date::DATE BETWEEN ov.s AND ov.e) AS mqls_in_overlap,
       (SELECT count(*) FROM acquisition.marketing_qualified_leads) AS mqls_total
FROM ov;

-- @P3.a MQL to closed deal conversion by origin
SELECT coalesce(l.origin, '(null)') AS origin,
       count(*) AS mqls,
       count(d.mql_id) AS closed_deals,
       round(100.0 * count(d.mql_id) / count(*), 1) AS conversion_pct
FROM acquisition.marketing_qualified_leads l
LEFT JOIN acquisition.closed_deals d USING (mql_id)
GROUP BY 1
UNION ALL
SELECT '(all)', count(*), count(d.mql_id), round(100.0 * count(d.mql_id) / count(*), 1)
FROM acquisition.marketing_qualified_leads l LEFT JOIN acquisition.closed_deals d USING (mql_id)
ORDER BY mqls DESC;

-- @P3.b Closed deals without a matching MQL
SELECT count(*) AS closed_deals, count(*) FILTER (WHERE l.mql_id IS NULL) AS deals_without_mql
FROM acquisition.closed_deals d LEFT JOIN acquisition.marketing_qualified_leads l USING (mql_id);

-- @P3.c Days from first contact to won
SELECT count(*) AS deals,
       round(median(date_diff('day', l.first_contact_date, d.won_date::DATE)), 1) AS median_days,
       min(date_diff('day', l.first_contact_date, d.won_date::DATE)) AS min_days,
       max(date_diff('day', l.first_contact_date, d.won_date::DATE)) AS max_days,
       count(*) FILTER (WHERE d.won_date::DATE < l.first_contact_date) AS won_before_first_contact
FROM acquisition.closed_deals d JOIN acquisition.marketing_qualified_leads l USING (mql_id);

-- @P4.a Closed-deal sellers found in sellers and with order items
WITH deal_sellers AS (SELECT DISTINCT seller_id FROM acquisition.closed_deals),
     sold AS (SELECT DISTINCT seller_id FROM ordering.order_items)
SELECT (SELECT count(*) FROM deal_sellers) AS deal_sellers,
       count(*) FILTER (WHERE s.seller_id IS NOT NULL) AS in_sellers_table,
       round(100.0 * count(*) FILTER (WHERE s.seller_id IS NOT NULL) / count(*), 1) AS in_sellers_pct,
       count(*) FILTER (WHERE s.seller_id IS NOT NULL AND o.seller_id IS NOT NULL) AS with_order_items,
       round(100.0 * count(*) FILTER (WHERE s.seller_id IS NOT NULL AND o.seller_id IS NOT NULL) / nullif(count(*) FILTER (WHERE s.seller_id IS NOT NULL), 0), 1) AS with_items_pct_of_found
FROM deal_sellers ds
LEFT JOIN sellers.sellers s USING (seller_id)
LEFT JOIN sold o USING (seller_id);

-- @P4.b Sellers by origin of record
SELECT (SELECT count(*) FROM sellers.sellers) AS sellers_total,
       (SELECT count(*) FROM sellers.sellers WHERE seller_id IN (SELECT seller_id FROM acquisition.closed_deals)) AS sellers_with_deal,
       (SELECT count(*) FROM sellers.sellers WHERE seller_id NOT IN (SELECT seller_id FROM acquisition.closed_deals)) AS sellers_without_deal,
       (SELECT count(DISTINCT seller_id) FROM ordering.order_items) AS sellers_with_items,
       (SELECT count(DISTINCT seller_id) FROM ordering.order_items WHERE seller_id NOT IN (SELECT seller_id FROM sellers.sellers)) AS item_sellers_not_in_sellers;

-- @P5.a Order status distribution
SELECT order_status, count(*) AS orders, round(100.0 * count(*) / sum(count(*)) OVER (), 3) AS pct
FROM ordering.orders GROUP BY 1 ORDER BY orders DESC;

-- @P6.a Share of orders with timestamps filled, per status
SELECT order_status, count(*) AS orders,
       round(100.0 * count(order_approved_at) / count(*), 2) AS approved_pct,
       round(100.0 * count(order_delivered_carrier_date) / count(*), 2) AS carrier_pct,
       round(100.0 * count(order_delivered_customer_date) / count(*), 2) AS delivered_pct
FROM ordering.orders GROUP BY 1 ORDER BY orders DESC;

-- @P7.a Timestamp order anomalies
SELECT 'delivered before carrier' AS anomaly,
       count(*) FILTER (WHERE order_delivered_customer_date < order_delivered_carrier_date) AS orders,
       count(*) FILTER (WHERE order_delivered_customer_date IS NOT NULL AND order_delivered_carrier_date IS NOT NULL) AS comparable_orders
FROM ordering.orders
UNION ALL SELECT 'carrier before approved',
       count(*) FILTER (WHERE order_delivered_carrier_date < order_approved_at),
       count(*) FILTER (WHERE order_delivered_carrier_date IS NOT NULL AND order_approved_at IS NOT NULL)
FROM ordering.orders
UNION ALL SELECT 'approved before purchase',
       count(*) FILTER (WHERE order_approved_at < order_purchase_timestamp),
       count(*) FILTER (WHERE order_approved_at IS NOT NULL)
FROM ordering.orders
UNION ALL SELECT 'delivered with no carrier date',
       count(*) FILTER (WHERE order_delivered_customer_date IS NOT NULL AND order_delivered_carrier_date IS NULL),
       count(*) FILTER (WHERE order_delivered_customer_date IS NOT NULL)
FROM ordering.orders
UNION ALL SELECT 'delivered with no approval date',
       count(*) FILTER (WHERE order_delivered_customer_date IS NOT NULL AND order_approved_at IS NULL),
       count(*) FILTER (WHERE order_delivered_customer_date IS NOT NULL)
FROM ordering.orders;

-- @P8.a Late deliveries (delivered date after estimated date)
WITH d AS (
  SELECT date_diff('day', order_estimated_delivery_date::DATE, order_delivered_customer_date::DATE) AS days_vs_est
  FROM ordering.orders WHERE order_delivered_customer_date IS NOT NULL)
SELECT count(*) AS delivered_orders,
       count(*) FILTER (WHERE days_vs_est > 0) AS late_orders,
       round(100.0 * count(*) FILTER (WHERE days_vs_est > 0) / count(*), 2) AS late_pct,
       median(days_vs_est) FILTER (WHERE days_vs_est > 0) AS median_days_late,
       max(days_vs_est) AS max_days_late
FROM d;

-- @P9.a Items handed to carrier after the shipping limit date
WITH i AS (
  SELECT oi.order_id, oi.order_item_id,
         date_diff('hour', oi.shipping_limit_date, o.order_delivered_carrier_date) AS hours_after_limit
  FROM ordering.order_items oi JOIN ordering.orders o USING (order_id)
  WHERE o.order_delivered_carrier_date IS NOT NULL)
SELECT count(*) AS items_with_carrier_date,
       count(*) FILTER (WHERE hours_after_limit > 0) AS items_after_limit,
       round(100.0 * count(*) FILTER (WHERE hours_after_limit > 0) / count(*), 2) AS after_limit_pct,
       median(hours_after_limit) FILTER (WHERE hours_after_limit > 0) AS median_hours_after_limit
FROM i;

-- @P9.b Late deliveries split by whether the seller met the shipping limit
WITH per_order AS (
  SELECT o.order_id,
         bool_or(o.order_delivered_carrier_date > oi.shipping_limit_date) AS seller_late,
         date_diff('day', o.order_estimated_delivery_date::DATE, o.order_delivered_customer_date::DATE) > 0 AS delivered_late
  FROM ordering.orders o JOIN ordering.order_items oi USING (order_id)
  WHERE o.order_delivered_carrier_date IS NOT NULL AND o.order_delivered_customer_date IS NOT NULL
  GROUP BY o.order_id, o.order_estimated_delivery_date, o.order_delivered_customer_date)
SELECT seller_late AS seller_missed_limit, count(*) AS orders,
       count(*) FILTER (WHERE delivered_late) AS late_to_customer,
       round(100.0 * count(*) FILTER (WHERE delivered_late) / count(*), 2) AS late_pct
FROM per_order GROUP BY 1 ORDER BY 1;

-- @P10.a Orders with items from more than one seller
WITH s AS (SELECT order_id, count(DISTINCT seller_id) AS sellers, count(*) AS items FROM ordering.order_items GROUP BY 1)
SELECT count(*) AS orders_with_items,
       count(*) FILTER (WHERE sellers > 1) AS multi_seller_orders,
       round(100.0 * count(*) FILTER (WHERE sellers > 1) / count(*), 2) AS multi_seller_pct,
       max(sellers) AS max_sellers_in_order,
       count(*) FILTER (WHERE items > 1) AS multi_item_orders,
       round(100.0 * count(*) FILTER (WHERE items > 1) / count(*), 2) AS multi_item_pct
FROM s;

-- @P10.b Orders without items
SELECT count(*) AS orders_without_items FROM ordering.orders o
WHERE NOT EXISTS (SELECT 1 FROM ordering.order_items oi WHERE oi.order_id = o.order_id);

-- @P11.a customer_id vs customer_unique_id
SELECT count(*) AS customer_rows, count(DISTINCT customer_id) AS distinct_customer_id,
       count(DISTINCT customer_unique_id) AS distinct_customer_unique_id,
       round(100.0 * (count(DISTINCT customer_id) - count(DISTINCT customer_unique_id)) / count(DISTINCT customer_id), 2) AS id_inflation_pct
FROM ordering.customers;

-- @P11.b Buyers with more than one order
WITH b AS (SELECT c.customer_unique_id, count(DISTINCT o.order_id) AS orders
           FROM ordering.orders o JOIN ordering.customers c USING (customer_id) GROUP BY 1)
SELECT count(*) AS buyers,
       count(*) FILTER (WHERE orders > 1) AS repeat_buyers,
       round(100.0 * count(*) FILTER (WHERE orders > 1) / count(*), 2) AS repeat_pct,
       max(orders) AS max_orders_per_buyer
FROM b;

-- @P11.c Orders whose customer_id has no customers row
SELECT count(*) AS orphan_orders FROM ordering.orders o
WHERE NOT EXISTS (SELECT 1 FROM ordering.customers c WHERE c.customer_id = o.customer_id);

-- @P12.a Orders by number of payment rows
WITH p AS (SELECT order_id, count(*) AS payment_rows, count(DISTINCT payment_type) AS types FROM ordering.order_payments GROUP BY 1)
SELECT count(*) AS orders_with_payments,
       count(*) FILTER (WHERE payment_rows > 1) AS multi_payment_orders,
       round(100.0 * count(*) FILTER (WHERE payment_rows > 1) / count(*), 2) AS multi_payment_pct,
       count(*) FILTER (WHERE types > 1) AS mixed_type_orders,
       max(payment_rows) AS max_payment_rows
FROM p;

-- @P12.b Payment type mix
SELECT payment_type, count(*) AS payment_rows, round(100.0 * count(*) / sum(count(*)) OVER (), 2) AS row_pct,
       round(sum(payment_value)) AS total_value, round(100.0 * sum(payment_value) / sum(sum(payment_value)) OVER (), 2) AS value_pct
FROM ordering.order_payments GROUP BY 1 ORDER BY payment_rows DESC;

-- @P12.c Orders without payment rows, and payment total vs item total
WITH items AS (SELECT order_id, sum(price + freight_value) AS items_total FROM ordering.order_items GROUP BY 1),
     pay AS (SELECT order_id, sum(payment_value) AS paid_total FROM ordering.order_payments GROUP BY 1)
SELECT (SELECT count(*) FROM ordering.orders o WHERE NOT EXISTS (SELECT 1 FROM ordering.order_payments p WHERE p.order_id = o.order_id)) AS orders_without_payment,
       count(*) AS orders_compared,
       count(*) FILTER (WHERE abs(items_total - paid_total) > 0.01) AS total_mismatch_orders,
       round(100.0 * count(*) FILTER (WHERE abs(items_total - paid_total) > 0.01) / count(*), 2) AS mismatch_pct
FROM items JOIN pay USING (order_id);

-- @P13.a Reviews per order
WITH r AS (SELECT order_id, count(*) AS reviews FROM feedback.order_reviews GROUP BY 1)
SELECT reviews AS reviews_per_order, count(*) AS orders FROM r GROUP BY 1
UNION ALL SELECT 0, count(*) FROM ordering.orders o WHERE NOT EXISTS (SELECT 1 FROM feedback.order_reviews r WHERE r.order_id = o.order_id)
ORDER BY 1;

-- @P13.b Review score distribution
SELECT review_score, count(*) AS reviews, round(100.0 * count(*) / sum(count(*)) OVER (), 2) AS pct
FROM feedback.order_reviews GROUP BY 1 ORDER BY 1;

-- @P13.c Review identifiers
SELECT count(*) AS review_rows, count(DISTINCT review_id) AS distinct_review_id,
       count(*) - count(DISTINCT review_id) AS repeated_review_id_rows,
       count(*) FILTER (WHERE order_id NOT IN (SELECT order_id FROM ordering.orders)) AS reviews_for_unknown_orders
FROM feedback.order_reviews;

-- @P14.a Review score by late vs on-time delivery
WITH r AS (
  SELECT rv.review_score,
         CASE WHEN date_diff('day', o.order_estimated_delivery_date::DATE, o.order_delivered_customer_date::DATE) > 0 THEN 'late' ELSE 'on time' END AS delivery
  FROM feedback.order_reviews rv JOIN ordering.orders o USING (order_id)
  WHERE o.order_delivered_customer_date IS NOT NULL)
SELECT delivery, count(*) AS reviews, round(avg(review_score), 2) AS avg_score,
       round(100.0 * count(*) FILTER (WHERE review_score <= 2) / count(*), 1) AS score_1_2_pct,
       round(100.0 * count(*) FILTER (WHERE review_score = 5) / count(*), 1) AS score_5_pct
FROM r GROUP BY 1 ORDER BY 1 DESC;

-- @P14.b Review score by days late bucket
WITH r AS (
  SELECT rv.review_score,
         date_diff('day', o.order_estimated_delivery_date::DATE, o.order_delivered_customer_date::DATE) AS d
  FROM feedback.order_reviews rv JOIN ordering.orders o USING (order_id)
  WHERE o.order_delivered_customer_date IS NOT NULL)
SELECT CASE WHEN d <= 0 THEN '1 on time' WHEN d <= 3 THEN '2 late 1-3 days' WHEN d <= 7 THEN '3 late 4-7 days' ELSE '4 late 8+ days' END AS bucket,
       count(*) AS reviews, round(avg(review_score), 2) AS avg_score,
       round(100.0 * count(*) FILTER (WHERE review_score <= 2) / count(*), 1) AS score_1_2_pct
FROM r GROUP BY 1 ORDER BY 1;

-- @P15.a Products without an English category translation
SELECT count(*) AS products,
       count(*) FILTER (WHERE product_category_name IS NULL) AS category_null,
       count(*) FILTER (WHERE product_category_name IS NOT NULL AND t.product_category_name IS NULL) AS category_not_translated,
       round(100.0 * count(*) FILTER (WHERE product_category_name IS NULL OR t.product_category_name IS NULL) / count(*), 2) AS no_english_pct
FROM catalog.products p
LEFT JOIN catalog.product_category_name_translation t USING (product_category_name);

-- @P15.b Untranslated non-null categories
SELECT p.product_category_name, count(*) AS products
FROM catalog.products p
WHERE p.product_category_name IS NOT NULL
  AND p.product_category_name NOT IN (SELECT product_category_name FROM catalog.product_category_name_translation)
GROUP BY 1 ORDER BY 2 DESC;
