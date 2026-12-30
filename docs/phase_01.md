# Phase 1 — SQL data quality investigation

## Mission

You have just joined the retail data team. Management does not fully trust the sales reports. Your first delivery is a defensible assessment and cleaning layer, not a dashboard.

## Tasks (in order)

1. **Inventory** — list tables, count rows and compare with expected business scale. Determine the intended grain and candidate keys.
2. **Profile** — measure nulls, blanks, distinct values, minimums/maximums, unexpected formats and possible outliers.
3. **Duplicates** — distinguish exact duplicate rows from conflicting business keys and valid repeated receipt lines. Document your deduplication policy.
4. **Standardisation** — design consistent identifiers, dates, currency, numeric types and categories. Keep the original raw values traceable.
5. **Relationships** — identify orphan store, product, customer and supplier references. Separate unknown references from legitimately anonymous customers.
6. **Business rules** — validate signed quantities, prices, discounts, transaction types and line totals. Do not assume all negative quantities or totals are errors.
7. **Reconciliation** — compare raw and cleaned daily totals and receipt counts with independent POS totals and ingestion logs.
8. **Incident** — investigate why several stores show no sales under their expected store identifiers on 2026-12-29. Use the calendar, ingestion logs and control totals. Distinguish commercial/operational explanations from technical failures. Do not assume all missing records have one root cause.
9. **Cleaning layer** — create clean tables/views or a staging layer; quarantine ambiguous or invalid records rather than silently dropping them.
10. **Quality scorecard** — record before/after counts, rejected rows and reasons, residual issues and next actions.

## Deliverables

- SQL scripts in `sql/` in logical execution order.
- A written quality assessment with findings, evidence and assumptions.
- Reproducible clean data or views, with raw source data preserved.
- Quality checks that demonstrate the chosen business rules.
- A concise incident report for the missing-store-sales scenario.

## Acceptance criteria

A teammate can replay the SQL against a fresh dataset. Raw rows stay unchanged. Counts and reconciliation differences are explained. Transformations are auditable and failures remain discoverable. No answers or cleaning SQL are provided in the starter repository.
