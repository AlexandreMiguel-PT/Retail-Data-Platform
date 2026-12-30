# Raw data dictionary

All raw source attributes are stored as TEXT intentionally. `raw_row_id` is a technical ingestion identifier, **not** a business primary key. Do not assume that any business key is unique, complete, correctly formatted or referentially valid.

| Table | Grain (intended) | Fields and meaning |
|---|---|---|
| raw_stores | A store | store_id, store_name, city, region, opening_date, status |
| raw_suppliers | A supplier | supplier_id, supplier_name, country, email, status |
| raw_products | A product | product_id, sku (catalogue code), product_name, category, supplier_id, unit_cost, list_price, currency, status |
| raw_customers | A loyalty member | customer_id, first_name, last_name, email, postal_code, signup_date, loyalty_status |
| raw_sales | A POS transaction line | sale_id, line_no, store_id, product_id, customer_id (nullable for anonymous sales), sale_timestamp, quantity (signed integer), unit_price, discount_amount, line_total, currency, payment_method, transaction_type, source_system, batch_id |
| raw_stock | A product/store/date observation | snapshot_date, store_id, product_id, on_hand, reorder_level, source_system |
| raw_store_calendar | A store per business date | business_date, store_id, planned_status |
| raw_ingestion_log | A planned daily store batch | batch_id, business_date, store_id, status, expected_rows (POS lines), received_rows (ingested lines), error_message |
| raw_pos_daily_totals | An independently reported POS store/day total | business_date, store_id, reported_transactions (distinct POS receipts), reported_net_sales, currency |

## Business expectations

- Sales and returns both exist. Returns may legitimately have negative quantities and line totals.
- Line totals should equal signed quantity × unit price minus the line's discount amount.
- Anonymous customers are valid; missing mandatory keys such as a product or store are not equivalent to anonymous sales.
- Monetary fields are intended to represent EUR with two decimals; dates are intended to use ISO 8601. Currency conversion is outside Phase 1 unless exchange rates are provided.
- Positive prices, reasonable quantity bounds, valid status domains and relationships should be validated; business-rule assumptions must be documented.
- The POS control totals refer to original events before ingestion. The received raw records may differ.
- The stock feed is sparse, not a complete inventory balance for all stores and products. Do not infer zero stock from an absent snapshot.
- The scenario's reference business date is 2026-12-29 (not the day you run the script).
